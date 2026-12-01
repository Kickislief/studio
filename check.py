#!/usr/bin/env python3
"""Geen-slop-controle voor Clipkamer-sites.

Leest HTML-bestanden (met hun CSS) en meldt tekenen van AI-slop en vergeten
regels. Alleen standaard-Python, geen installatie nodig.

Gebruik:
  python3 check.py <map-of-bestand> [--soort studio|concept|klant|demo]
                   [--negeer T1,C5] [--alleen-fouten]

Soorten:
  studio   onze eigen site (studio.clipkamer.eu)
  concept  privé conceptsite voor een eigenaar (noindex + conceptlabel verplicht)
  klant    live site van een klant
  demo     voorbeeldsite met verzonnen zaak (Unsplash mag, met vermelding)

Negeren op één regel: zet "slop-ok" in een commentaar op dezelfde regel,
bv. <!-- slop-ok: T1 citaat --> of /* slop-ok */.

Exitcode 1 als er fouten zijn, anders 0.
"""
import argparse
import html.parser
import os
import re
import sys
from collections import Counter, defaultdict

FOUT, WAARSCHUWING = "FOUT", "let op"

# ---------------------------------------------------------------- woordlijsten

STOCK_NL = [
    "ontdek", "naadloos", "tot in de puntjes", "met passie", "passie voor",
    "uw partner in", "jouw partner in", "op maat gemaakt", "beleef", "ervaar de",
    "naar een hoger niveau", "volgende niveau", "in een handomdraai", "zorgeloos",
    "niet zomaar", "meer dan alleen", "welkom op onze website", "staat centraal",
    "unieke ervaring", "culinaire reis", "smaakexplosie", "verborgen parel",
    "in het hart van", "waar kwaliteit", "kwaliteit en service", "uw wens is",
    "alles onder één dak", "één ding is zeker", "of je nu", "of u nu",
    "laat je verrassen", "laat u verrassen", "vakmanschap en passie",
    "wij staan voor u klaar", "wij staan klaar", "zonder gedoe",
]
STOCK_EN = [
    "seamless", "elevate", "unlock", "delve", "journey", "crafted with",
    "curated", "game-changer", "cutting-edge", "world-class", "best-in-class",
    "next level", "look no further", "whether you're", "in today's",
    "tapestry", "testament to", "vibrant", "nestled", "hidden gem",
    "state-of-the-art", "empower", "supercharge", "effortless",
]
PLACEHOLDERS = [
    r"lorem ipsum", r"\bTODO\b", r"\bTBD\b", r"\bXXX\b", r"\[naam\]",
    r"\{\{.*?\}\}", r"your company", r"bedrijfsnaam", r"example@",
    r"0123 ?45 ?67 ?89", r"123 main",
]
# Op demo's en onze eigen voorbeelden mag een eerlijk verzonnen adres; op klantsites niet.
NEP_ADRES = [r"voorbeeldstraat", r"03 000 00 00", r"\b0{3} ?0{2} ?0{2}\b"]
SUPERLATIEF = [r"\bde beste\b", r"\bnummer 1\b", r"#1\b", r"100% tevreden",
               r"\bbeste van\b", r"\bgoedkoopste\b", r"\bsnelste\b"]
GROEN = [r"\bduurza(am|me)", r"milieuvriendelijk", r"\becologisch", r"\bgroene? (energie|stroom|hosting|website|keuze|zaak)",
         r"\beco\b", r"co2-neutraal", r"klimaatneutraal", r"\bgreen hosting"]
VERBODEN_FONTS = ["inter", "playfair display", "cormorant", "instrument serif",
                  "fraunces"]
TRACKERS = ["googletagmanager.com", "google-analytics.com", "gtag(", "fbq(",
            "connect.facebook.net", "hotjar", "clarity.ms", "tiktok.com/i18n/pixel"]
AI_BEELD = ["oaidalleapi", "midjourney", "replicate.delivery", "dall-e",
            "ai-generated", "stable-diffusion"]

# Echte emoji; sterren (★) en vinkjes (✓) voor scores tellen niet mee.
EMOJI = re.compile("[\U0001F300-\U0001FAFF\U0001F000-\U0001F2FF]|[\u2600-\u27BF]\uFE0F")
ARROWS = re.compile(r"(→|↗|⟶|➜|➔|->|»)")
DASH_FRAG = re.compile(r"[^\W\d]\s[—–]\s[^\W\d]")   # woord — woord, niet 12:00 – 15:00
BEREIK = re.compile(r"(maandag|dinsdag|woensdag|donderdag|vrijdag|zaterdag|zondag|januari|februari|maart|april|mei|juni|juli|augustus|september|oktober|november|december|\bma|\bdi|\bwo|\bdo|\bvr|\bza|\bzo)\s[–]\s", re.I)
MIDDOT = re.compile(r"\S\s·\s\S")
BIGNUM = re.compile(r"^\s*[+€]?\d[\d.,]*\s*(%|\+|k\+?|x|/7)?\s*$", re.I)
VLAK = re.compile(r"\b(html|body|main|section|header|footer|nav|aside)\b|:root|section|band|strip|panel|paneel|wrap|block|blok|hero|card|kaart|box|\.s\b|bg")
NUMMARK = re.compile(r"^\s*0\d[\s.)]*$")

# ---------------------------------------------------------------- kleuren


def hex_rgb(h):
    h = h.lstrip("#")
    if len(h) in (3, 4):
        h = "".join(c * 2 for c in h[:3])
    if len(h) not in (6, 8):
        return None
    try:
        return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))
    except ValueError:
        return None


def parse_colors(text):
    out = []
    for m in re.finditer(r"#[0-9a-fA-F]{3,8}\b", text):
        c = hex_rgb(m.group(0))
        if c:
            out.append((m.group(0), c))
    for m in re.finditer(r"rgba?\(\s*(\d+)[ ,]+(\d+)[ ,]+(\d+)", text):
        out.append((m.group(0) + ")", tuple(int(x) for x in m.groups())))
    return out


def dist(a, b):
    return sum((x - y) ** 2 for x, y in zip(a, b)) ** 0.5


DEFAULT_KLEUREN = {
    "crème #F4F1EA (standaard AI-achtergrond)": (0xF4, 0xF1, 0xEA),
    "terracotta #D97757 (standaard AI-accent)": (0xD9, 0x77, 0x57),
}


def is_acid(c):
    """Zuur geelgroen (#C6FF00-achtig). Signaalgeel (#FFD21F) valt erbuiten."""
    r, g, b = c
    return g > 200 and b < 90 and r > 120 and g > r + 15


def hue(c):
    r, g, b = [x / 255 for x in c]
    mx, mn = max(r, g, b), min(r, g, b)
    if mx == mn:
        return None
    d = mx - mn
    if mx == r:
        h = ((g - b) / d) % 6
    elif mx == g:
        h = (b - r) / d + 2
    else:
        h = (r - g) / d + 4
    return h * 60


def is_warm_neutral(c):
    return c[0] - c[2] >= 6


# ---------------------------------------------------------------- parser

class Pagina(html.parser.HTMLParser):
    SKIP = {"script", "style", "noscript", "template", "svg"}

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.stack = []
        self.texts = []      # (line, text, context-tags, element attrs-stack)
        self.tags = []       # (line, tag, attrs)
        self.styles = []     # (line, css)
        self.scripts = []    # (line, js)
        self.inline_styles = []  # (line, style)
        self._style_line = None
        self._script_line = None
        self.skip_depth = 0
        self.lang = None

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        line = self.getpos()[0]
        self.tags.append((line, tag, a))
        if tag == "html":
            self.lang = a.get("lang")
        if a.get("style"):
            self.inline_styles.append((line, a["style"]))
        if tag in ("br", "img", "meta", "link", "input", "hr", "source", "wbr"):
            return
        self.stack.append((tag, a))
        if tag in self.SKIP:
            self.skip_depth += 1
        if tag == "style":
            self._style_line = line
        if tag == "script":
            self._script_line = line

    def handle_endtag(self, tag):
        for i in range(len(self.stack) - 1, -1, -1):
            if self.stack[i][0] == tag:
                for t, _ in self.stack[i:]:
                    if t in self.SKIP:
                        self.skip_depth -= 1
                del self.stack[i:]
                break

    def handle_data(self, data):
        line = self.getpos()[0]
        top = self.stack[-1][0] if self.stack else None
        if top == "style":
            self.styles.append((self._style_line or line, data))
            return
        if top == "script":
            self.scripts.append((self._script_line or line, data))
            return
        if self.skip_depth or not data.strip():
            return
        ctx = [t for t, _ in self.stack]
        self.texts.append((line, data, ctx, list(self.stack)))


# ---------------------------------------------------------------- controle

class Rapport:
    def __init__(self, negeer, bronregels):
        self.hits = []
        self.negeer = negeer
        self.bron = bronregels

    def add(self, ernst, code, pad, line, msg, stuk=""):
        if code in self.negeer:
            return
        if line and 0 < line <= len(self.bron.get(pad, [])):
            if "slop-ok" in self.bron[pad][line - 1]:
                return
        hit = (ernst, code, pad, line, msg, stuk.strip()[:90])
        if any(h[1:5] == hit[1:5] for h in self.hits):
            return
        if code in ("C3", "C5", "C6") and any(h[1] == code and h[2] == pad and h[4] == msg for h in self.hits):
            return  # zelfde lettertype, afronding of kleur maar één keer melden
        self.hits.append(hit)


VARS = {}


def declaraties(decl):
    for part in decl.split(";"):
        if ":" in part:
            k, v = part.split(":", 1)
            yield k.strip().lower(), v.strip()


def los_vars_op(val, vars_, diepte=0):
    """Vervangt var(--x) door de waarde van --x (twee niveaus diep)."""
    if "var(" not in val or diepte > 2:
        return val
    def sub(m):
        return vars_.get(m.group(1).lower(), m.group(2) or "")
    return los_vars_op(re.sub(r"var\(\s*(--[\w-]+)\s*(?:,\s*((?:[^()]|\([^()]*\))*))?\)", sub, val), vars_, diepte + 1)


FRAMER_RUNTIME = re.compile(r"__framer-badge|framer-badge|text-styles-preset-reset|framer-editor")


def css_rules(css):
    """Geeft (positie van de selector, selector, declaraties) voor elke binnenste regel."""
    for m in re.finditer(r"([^{}]+)\{([^{}]*)\}", css):
        g = m.group(1)
        g_no_comment = re.sub(r"/\*.*?\*/", lambda c: " " * len(c.group(0)), g, flags=re.S)
        lead = len(g_no_comment) - len(g_no_comment.lstrip())
        yield m.start(1) + lead, g_no_comment.strip(), m.group(2)


def check_css(r, pad, base_line, css, soort, bgs, shadows, glass):
    for off, sel, decl in css_rules(css):
        line = base_line + css.count("\n", 0, off)
        d = decl.lower()
        s = sel.lower()
        if s.startswith("@font-face") or FRAMER_RUNTIME.search(s):
            continue  # lettertype-declaraties en Framers eigen badge/reset zijn geen ontwerpkeuze
        if re.search(r"(?<![\w-])(--framer-)?font-style\s*:\s*italic", d) and re.search(r"\bh[1-6]\b|title|kop|heading", s):
            r.add(FOUT, "C1", pad, line, "Schuine kop. Kick wil nooit schuine koppen.", sel)
        if "uppercase" in d:
            ls = re.search(r"letter-spacing\s*:\s*([\d.]+)(em|px)", d)
            if ls and ((ls.group(2) == "em" and float(ls.group(1)) >= 0.05) or
                       (ls.group(2) == "px" and float(ls.group(1)) >= 1)):
                r.add(WAARSCHUWING, "C2", pad, line,
                      "Hoofdletters met letterafstand: het typische labeltje boven een kop.", sel)
        for fm in re.finditer(r"font-family\s*:\s*([^;]+)", d):
            first = fm.group(1).split(",")[0].strip(" '\"")
            if first in VERBODEN_FONTS:
                r.add(WAARSCHUWING, "C3", pad, line, f"Standaardlettertype '{first}'.", sel)
            if "mono" in first and re.search(r"label|meta|tag|eyebrow|small|caption", s):
                r.add(WAARSCHUWING, "C4", pad, line, "Monospace voor kleine labels.", sel)
        for rm in re.finditer(r"border-radius\s*:\s*([^;]+)", d):
            vals = re.findall(r"([\d.]+)(px|rem|em)", rm.group(1))
            for v, u in vals:
                px = float(v) * (16 if u in ("rem", "em") else 1)
                if 8 < px < 99:
                    r.add(WAARSCHUWING, "C5", pad, line,
                          f"Afronding {v}{u}. Kick wil 4px; pillen en cirkels mogen.", sel)
                    break
        for prop, val in declaraties(decl):
            if prop.startswith("--"):
                continue  # een variabele definiëren is nog geen kleur gebruiken
            val = los_vars_op(val, VARS)
            for naam, c in parse_colors(val):
                for label, ref in DEFAULT_KLEUREN.items():
                    if "crème" in label and not prop.startswith("background"):
                        continue  # crème als tekstkleur op donker is geen crème pagina
                    if dist(c, ref) < 12 and (is_warm_neutral(c) or "crème" not in label):
                        r.add(WAARSCHUWING, "C6", pad, line, f"Standaardkleur: {label}.", f"{sel} {{{prop}: {naam}}}")
                if is_acid(c):
                    r.add(WAARSCHUWING, "C6", pad, line, "Standaardkleur: zuurgroen accent.", f"{sel} {{{prop}: {naam}}}")
        if re.search(r"background(-color)?\s*:", d):
            bgval = re.search(r"background(-color)?\s*:([^;]+)", d).group(2)
            if "gradient" not in bgval and "url(" not in bgval:
                for naam, c in parse_colors(bgval):
                    bgs.append((line, naam, c, sel))
            bgm = re.search(r"background(-image)?\s*:([^;]*gradient\([^;]+)", d)
            if bgm and "url(" not in bgm.group(2):
                cols = [c for _, c in parse_colors(bgm.group(2))]
                hues = [hue(c) for c in cols if max(c) - min(c) > 40]
                hues = [h for h in hues if h is not None]
                spread = max((min(abs(a - b), 360 - abs(a - b)) for a in hues for b in hues), default=0)
                if spread > 30:
                    r.add(WAARSCHUWING, "C7", pad, line, "Kleurverloop als decoratie.", sel)
        sh = re.search(r"box-shadow\s*:\s*([^;]+)", d)
        if sh and "none" not in sh.group(1):
            shadows[sh.group(1).strip()].append((line, sel))
        if "backdrop-filter" in d and "none" not in d.split("backdrop-filter")[1][:20]:
            glass.append((line, sel))
        if re.search(r"position\s*:\s*fixed", d) and re.search(r"bottom\s*:\s*0", d):
            r.add(WAARSCHUWING, "L11", pad, line,
                  "Vaste balk onderaan (\"knopbalkje\"). Kick wil die niet.", sel)
        if re.search(r"outline\s*:\s*(none|0)", d) and ":focus" in s and "focus-visible" not in s:
            r.add(FOUT, "K10", pad, line, "Focus weggehaald zonder :focus-visible ervoor in de plaats.", sel)


def text_checks(r, pad, line, txt, ctx, soort):
    t = " ".join(txt.split())
    low = t.lower()
    if "title" in ctx:
        return  # de <title> volgt eigen regels (naam | plaats)
    in_link = any(c in ("a", "button") for c in ctx)
    in_kop = any(re.fullmatch(r"h[1-6]", c) for c in ctx)
    if any(not (m.group(0)[2] == "–" and BEREIK.search(t[max(0, m.start() - 12):m.end() + 12]))
           for m in DASH_FRAG.finditer(t)):
        r.add(WAARSCHUWING, "T1", pad, line, "Gedachtestreepje als zinsknip (woord — stukje).", t)
    if MIDDOT.search(t):
        r.add(WAARSCHUWING, "T2", pad, line, "Middenpunt-reeks (A · B · C).", t)
    if in_link and ARROWS.search(t):
        r.add(WAARSCHUWING, "T3", pad, line, "Pijltje in link- of knoptekst.", t)
    if EMOJI.search(t):
        r.add(WAARSCHUWING, "T4", pad, line, "Emoji in de tekst.", t)
    for w in STOCK_NL + STOCK_EN:
        if re.search(r"(?<!\w)" + re.escape(w) + r"(?!\w)", low):
            r.add(WAARSCHUWING, "T5", pad, line, f"Holle stockzin: '{w}'.", t)
    for p in PLACEHOLDERS + (NEP_ADRES if soort in ("klant", "concept") else []):
        if re.search(p, t, re.I):
            r.add(FOUT, "T6", pad, line, "Opvultekst of placeholder.", t)
    if re.search(r"beste\s+(google[- ])?reviews?", low):
        r.add(FOUT, "T7", pad, line,
              "\"Beste reviews\" = selectief tonen. ACM: zeg waar reviews vandaan komen en hoe je kiest.", t)
    for p in SUPERLATIEF:
        if re.search(p, low):
            r.add(WAARSCHUWING, "T8", pad, line, "Superlatief: alleen met bewijs.", t)
    for p in GROEN:
        if re.search(p, low):
            r.add(WAARSCHUWING, "T9", pad, line,
                  "Groene claim: sinds 27-09-2026 alleen met erkend bewijs.", t)
    if in_kop and len(t.split()) > 14:
        r.add(WAARSCHUWING, "L10", pad, line, f"Lange kop ({len(t.split())} woorden).", t)
    if in_kop and t.isupper() and len(t) > 12:
        r.add(WAARSCHUWING, "T11", pad, line, "Kop volledig in hoofdletters; gebruik zinsletters.", t)


def check_file(pad, soort, negeer, extra_css):
    raw = open(pad, encoding="utf-8", errors="replace").read()
    r = Rapport(negeer, {pad: raw.splitlines()})
    p = Pagina()
    p.feed(raw)
    full_lower = raw.lower()

    bgs, glass = [], []
    shadows = defaultdict(list)
    alle_css = " ".join(c for _, c in p.styles) + " ".join(c for _, c in extra_css) + \
        " ".join(";" + st for _, st in p.inline_styles)
    VARS.clear()
    for m in re.finditer(r"(--[\w-]+)\s*:\s*([^;{}]+)", alle_css):
        VARS.setdefault(m.group(1).lower(), m.group(2).strip())
    for line, css in p.styles:
        check_css(r, pad, line, css, soort, bgs, shadows, glass)
    for cpath, css in extra_css:
        check_css(r, cpath, 1, css, soort, bgs, shadows, glass)
    for line, st in p.inline_styles:
        check_css(r, pad, line, "style-attribuut{" + st + "}", soort, bgs, shadows, glass)

    # kleine tintverschillen
    uniek = {}
    for line, naam, c, sel in bgs:
        # Alleen effen vlakken van grote blokken in grijs of gebroken wit/zwart: daar zie je tintvlakken.
        if max(c) - min(c) < 30 and VLAK.search(sel.lower()):
            uniek.setdefault(c, (line, naam, sel))
    cols = list(uniek.items())
    gemeld = set()
    for i in range(len(cols)):
        for j in range(i + 1, len(cols)):
            d = dist(cols[i][0], cols[j][0])
            if 1 <= d < 10 and (cols[j][0] not in gemeld):
                gemeld.add(cols[j][0])
                r.add(WAARSCHUWING, "C10", pad, cols[j][1][0],
                      f"Klein tintverschil tussen achtergronden {cols[i][1][1]} en {cols[j][1][1]}.",
                      cols[j][1][2])
    for sh, plekken in shadows.items():
        if len(plekken) >= 4:
            r.add(WAARSCHUWING, "C8", pad, plekken[0][0],
                  f"Zelfde schaduw {len(plekken)} keer: het kaartjes-sjabloon.", sh)
    is_framer = "data-framer-name" in raw  # Framer zet elk blok per breakpoint dubbel in de HTML
    if len(glass) > 4 and not is_framer:
        r.add(WAARSCHUWING, "C9", pad, glass[4][0],
              f"Glaseffect op {len(glass)} plekken. Houd het bij de vaste plekken: pil, infostrook, labels, reviewkaart.",
              glass[4][1])

    # tekst
    for line, txt, ctx, stack in p.texts:
        text_checks(r, pad, line, txt, ctx, soort)
    alle_tekst = " ".join(" ".join(t.split()) for _, t, _, _ in p.texts)
    eigen_tekst = re.sub(r"“[^”]*”|\"[^\"]*\"|„[^”“]*[”“]", "", alle_tekst)  # citaten van klanten tellen niet
    if eigen_tekst.count("!") > 2:
        r.add(WAARSCHUWING, "T10", pad, 0, f"{eigen_tekst.count('!')} uitroeptekens op de pagina (citaten niet meegeteld).")

    # reviews: zeggen welke je toont en wanneer je ze overnam (ACM)
    heeft_citaat = re.search(r"“[^”]{12,}”", alle_tekst)
    over_reviews = re.search(r"review|beoordeling|recensie|★", alle_tekst, re.I)
    voorbeeld_label = any(" ".join(t.split()).lower() in ("voorbeeld", "voorbeeldreview") for _, t, _, _ in p.texts)
    if heeft_citaat and over_reviews and not voorbeeld_label and not re.search(
            r"meest recente|nieuwste|willekeurig|gekozen|selectie|overgenomen|opgehaald|verzonnen review",
            alle_tekst, re.I):
        r.add(FOUT if soort == "klant" else WAARSCHUWING, "T12", pad, 0,
              "Reviews zonder uitleg welke je toont en wanneer overgenomen, bv. "
              "\"De 3 meest recente Google-reviews, overgenomen op 1 december 2026.\"")

    # italic in koppen via <em>/<i>
    for line, txt, ctx, _ in p.texts:
        if any(re.fullmatch(r"h[1-6]", c) for c in ctx) and any(c in ("em", "i") for c in ctx):
            r.add(FOUT, "C1", pad, line, "Schuin woord in een kop (<em>/<i>).", txt)

    # structuur: eyebrows, nummers, statistiekgrids, kaarten
    for idx, (line, tag, a) in enumerate(p.tags):
        cls = (a.get("class") or "").lower()
        if re.search(r"eyebrow|kicker|overline|pretitle|supertitle", cls):
            r.add(WAARSCHUWING, "L1", pad, line, "Labeltje boven een kop (eyebrow).", cls)
    nummers = [(l, t) for l, t, _, _ in p.texts if NUMMARK.match(t)]
    if len(nummers) >= 3:
        r.add(WAARSCHUWING, "L2", pad, nummers[0][0],
              "Genummerde blokken 01/02/03: alleen als het echt een volgorde is.")
    grote = [(l, t) for l, t, _, _ in p.texts if BIGNUM.match(t) and len(t.strip()) <= 7]
    if len(grote) >= 3:
        r.add(WAARSCHUWING, "L3", pad, grote[0][0],
              "Rij grote cijfers (statistiekgrid): vaak verzonnen of zonder bron.",
              " ".join(t.strip() for _, t in grote[:5]))
    kaartcls = Counter()
    for line, tag, a in p.tags:
        for c in (a.get("class") or "").split():
            if "card" in c.lower() or "kaart" in c.lower():
                kaartcls[c] += 1
    for c, n in kaartcls.items():
        if n >= 6:
            r.add(WAARSCHUWING, "L4", pad, 0, f"{n} identieke kaarten (.{c}).")

    js = " ".join(s for _, s in p.scripts).lower()
    if re.search(r"data-aos|fade-up|scroll-reveal|\.reveal\b", full_lower) or (
            "intersectionobserver" in js and re.search(r"opacity|reveal|fade|animate", js)):
        r.add(WAARSCHUWING, "L5", pad, 0, "Scroll-animaties (in- en uitfaden bij scrollen).")
    for line, tag, a in p.tags:
        if tag in ("video", "audio") and "autoplay" in a:
            r.add(WAARSCHUWING, "L6", pad, line, "Autoplay.")
    for t in TRACKERS:
        if t in full_lower:
            ernst = FOUT if soort in ("klant", "concept", "studio") else WAARSCHUWING
            r.add(ernst, "L7", pad, 0, f"Tracker gevonden ({t}): cookies vragen toestemming.")
    for line, tag, a in p.tags:
        src = (a.get("src") or "").lower()
        if tag == "iframe" and re.search(r"google\.[a-z.]+/maps|maps\.google|youtube\.com|youtube-nocookie", src):
            r.add(FOUT, "L8", pad, line, "Ingesloten Maps/YouTube: zet cookies. Gebruik een afbeelding met link.", src)
        href = (a.get("href") or "").lower()
        if tag == "a" and href.endswith(".pdf") and not href.startswith("http"):  # bronnen elders zijn geen kaart
            r.add(WAARSCHUWING, "L9", pad, line, "Link naar pdf: staat de kaart ook als tekst op de pagina?",
                  a.get("href"))

    # beeld
    imgs = [(l, a) for l, t, a in p.tags if t == "img"]
    for line, a in imgs:
        if "alt" not in a:
            r.add(FOUT, "I2", pad, line, "Afbeelding zonder alt-attribuut.", a.get("src", ""))
        src = (a.get("src") or "").lower()
        if any(k in src for k in AI_BEELD):
            r.add(WAARSCHUWING, "I3", pad, line, "Lijkt een AI-beeld.", src)
    if "unsplash" in full_lower:
        if soort in ("klant", "concept"):
            r.add(FOUT, "I1", pad, 0, "Unsplash-foto op een klantsite: gebruik foto's van de zaak zelf.")
        elif soort == "demo" and "foto's: unsplash" not in alle_tekst.lower().replace("\u2019", "'"):
            r.add(WAARSCHUWING, "I1", pad, 0, "Unsplash zonder \"Foto's: Unsplash\" in de footer.")
    if re.search(r"googlelogo|google\.com/images/branding", full_lower):
        r.add(FOUT, "I4", pad, 0, "Google-logo gebruikt.")

    # techniek en regels
    metas = [a for _, t, a in p.tags if t == "meta"]
    robots = " ".join((a.get("content") or "").lower() for a in metas if (a.get("name") or "").lower() == "robots")
    if not p.lang:
        r.add(FOUT, "K6", pad, 1, "Geen lang-attribuut op <html>.")
    if not any((a.get("name") or "").lower() == "viewport" for a in metas):
        r.add(FOUT, "K7", pad, 0, "Geen viewport-meta.")
    if not any(t == "title" for _, t, _ in p.tags):
        r.add(FOUT, "K8", pad, 0, "Geen <title>.")
    if soort == "concept":
        if "noindex" not in robots:
            r.add(FOUT, "K1", pad, 0, "Concept zonder noindex.")
        if "concept door clipkamer" not in alle_tekst.lower():
            r.add(FOUT, "K1", pad, 0, "Conceptlabel \"Concept door Clipkamer\" ontbreekt.")
        for line, t, a in p.tags:
            if t == "input" and (a.get("type") or "text").lower() not in ("hidden", "submit", "button"):
                naam = (a.get("name") or a.get("aria-label") or a.get("placeholder") or "").lower()
                if "code" not in naam:
                    r.add(FOUT, "K2", pad, line, "Invoerveld op een concept. Alleen het codeveld mag.", str(a))
    if soort in ("klant", "concept"):
        if not re.search(r'href=["\']tel:', raw, re.I):
            r.add(WAARSCHUWING, "K4", pad, 0, "Geen klikbaar telefoonnummer (tel:).")
        if not re.search(r"maandag|dinsdag|woensdag|donderdag|vrijdag|zaterdag|zondag|\bma\b|\bdi\b|openingsuren|\d{1,2}[:.]\d{2}", alle_tekst.lower()):
            r.add(WAARSCHUWING, "K5", pad, 0, "Geen openingsuren als tekst gevonden.")
    if soort in ("klant", "studio"):
        if not re.search(r"\bBE ?0\d{3}[ .]?\d{3}[ .]?\d{3}|ondernemingsnummer|\bKBO\b|\bKVK\b|\bKvK\b", alle_tekst):
            r.add(WAARSCHUWING, "K3", pad, 0, "Geen ondernemingsnummer (KBO/KVK) op de pagina.")
    if re.search(r"animation\s*:|transition\s*:", " ".join(c for _, c in p.styles).lower()) and \
            "prefers-reduced-motion" not in full_lower:
        r.add(WAARSCHUWING, "K9", pad, 0, "Animaties zonder prefers-reduced-motion.")
    return r.hits


def linked_css(pad):
    raw = open(pad, encoding="utf-8", errors="replace").read()
    out = []
    for m in re.finditer(r'<link[^>]+rel=["\']stylesheet["\'][^>]*href=["\']([^"\':]+)["\']', raw, re.I):
        cp = os.path.normpath(os.path.join(os.path.dirname(pad), m.group(1)))
        if os.path.isfile(cp):
            out.append((cp, open(cp, encoding="utf-8", errors="replace").read()))
    return out


def main():
    ap = argparse.ArgumentParser(description="Geen-slop-controle voor Clipkamer-sites")
    ap.add_argument("pad")
    ap.add_argument("--soort", default="klant", choices=["studio", "concept", "klant", "demo"])
    ap.add_argument("--negeer", default="")
    ap.add_argument("--alleen-fouten", action="store_true")
    args = ap.parse_args()
    negeer = {x.strip().upper() for x in args.negeer.split(",") if x.strip()}

    files = []
    if os.path.isdir(args.pad):
        for root, _, names in os.walk(args.pad):
            files += [os.path.join(root, n) for n in names if n.endswith(".html")]
    else:
        files = [args.pad]

    alle = []
    for f in sorted(files):
        alle += check_file(f, args.soort, negeer, linked_css(f))
    if args.alleen_fouten:
        alle = [h for h in alle if h[0] == FOUT]

    per_file = defaultdict(list)
    for h in alle:
        per_file[h[2]].append(h)
    for f, hits in per_file.items():
        print(f"\n{f}")
        for ernst, code, _, line, msg, stuk in sorted(hits, key=lambda h: (h[0] != FOUT, h[3] or 0)):
            loc = f"r{line}" if line else "pagina"
            print(f"  {ernst:5} {code:4} {loc:7} {msg}" + (f"\n{'':20}» {stuk}" if stuk else ""))
    n_f = sum(1 for h in alle if h[0] == FOUT)
    n_w = len(alle) - n_f
    print(f"\n{len(files)} bestand(en): {n_f} fout(en), {n_w} om na te kijken.")
    if not alle:
        print("Schoon.")
    sys.exit(1 if n_f else 0)


if __name__ == "__main__":
    main()
