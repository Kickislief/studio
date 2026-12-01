# Geen slop: regels voor elke Clipkamer-site

Een site is slop als hij ook voor elke andere zaak had kunnen bestaan. Deze lijst houdt dat tegen. De regels met een code controleert `check.py` automatisch. De regels onder "Mensencheck" kan alleen een mens beoordelen: Kick kijkt die na voor een site de deur uit gaat.

Ernst: **fout** moet weg voor oplevering. **Let op** betekent: nakijken, en weghalen tenzij er een echte reden is. Een echte reden noteer je met `slop-ok` in een commentaar op dezelfde regel.

## Tekst

| Code | Regel | Waarom | Zo los je het op |
|---|---|---|---|
| T1 | Geen gedachtestreepje als zinsknip ("Snel — en zonder gedoe") | Typisch AI-ritme | Twee zinnen, of een komma |
| T2 | Geen reeksen met middenpunten ("Knippen · Kleuren · Stylen") | Sjabloon-opsomming | Gewone zin of een echte lijst |
| T3 | Geen pijltjes in link- of knoptekst ("Boek nu →") | Overbodige versiering | De knop zegt wat er gebeurt: "Maak een afspraak" |
| T4 | Geen emoji | Leest als een AI-post | Weg. Sterren bij een score mogen |
| T5 | Geen holle stockzinnen ("ontdek", "met passie", "in het hart van", "seamless", "elevate") | Past op elke zaak, zegt niets | Een feit van deze zaak: een gerecht, een straat, een uur |
| T6 | Geen opvultekst (lorem ipsum, TODO, [naam], nepadres op een klantsite) | Vergeten werk | Echte inhoud van de zaak |
| T7 | Nooit "beste reviews" | ACM: selectief tonen is misleidend | "Echte Google-reviews", met bron, keuze en datum |
| T8 | Geen superlatieven zonder bewijs ("de beste", "nummer 1") | Misleidende reclame | Laat een feit het werk doen |
| T9 | Geen groene claims zonder erkend bewijs ("duurzaam", "milieuvriendelijk") | Verboden sinds 27 september 2026 | Alleen met een echt certificaat dat de zaak heeft |
| T10 | Hoogstens twee uitroeptekens per pagina | Schreeuwerig | Punt |
| T11 | Koppen in zinsletters, niet in hoofdletters | Sjabloon | "Onze kaart", niet "ONZE KAART" |
| T12 | Bij reviews altijd zeggen welke je toont en wanneer je ze overnam | ACM: bron en keuze uitleggen | "De 3 meest recente Google-reviews, overgenomen op 1 december 2026." |

## Typografie en kleur

| Code | Regel | Waarom | Zo los je het op |
|---|---|---|---|
| C1 | Nooit schuine koppen, ook geen schuin woord in een kop | Kicks smaak; standaard AI-truc | Rechtop, één gewicht |
| C2 | Geen hoofdletters met letterafstand als labeltje | Het bekendste AI-sjabloon | Weg, of gewone kleine tekst |
| C3 | Niet de standaardlettertypes: Inter, Playfair Display, Cormorant, Instrument Serif, Fraunces | Overal hetzelfde | Een letter die past bij de zaak |
| C4 | Geen monospace voor kleine labels | Sjabloon | Zelfde familie, ander gewicht |
| C5 | Afronding 4px; alleen pillen en cirkels groter | Kicks smaak; "AI-bubbels" | `border-radius: 4px` |
| C6 | Niet de standaardkleuren: crème #F4F1EA, terracotta #D97757, zuurgroen | Elke AI-site | Kleuren uit hun logo, gevel, foto's |
| C7 | Geen kleurverloop als decoratie | Sjabloon | Effen vlak of een foto |
| C8 | Niet dezelfde zachte schaduw onder alles | Kaartjes-sjabloon | Geen schaduw, of één bewuste |
| C9 | Glaseffect alleen op de vaste plekken (pil, infostrook, labels, reviewkaart) | Te veel glas wordt een sjabloon | Effen achtergrond |
| C10 | Geen kleine tintverschillen tussen vlakken | Kick ziet het als grauw | Zelfde kleur als de pagina, of echt anders |

## Opbouw

| Code | Regel | Waarom | Zo los je het op |
|---|---|---|---|
| L1 | Geen labeltje boven elke kop | Sjabloon | De kop zegt het zelf |
| L2 | Geen 01/02/03 tenzij het echt een volgorde is | Nep-structuur | Alleen bij stappen |
| L3 | Geen rij grote cijfers ("500+", "98%") | Meestal verzonnen | Alleen echte cijfers met bron, liefst niet |
| L4 | Geen rijen identieke kaartjes | Sjabloon | Wissel breedte, foto, uitlijning |
| L5 | Geen scroll-animaties | Generiek en traag | Hoogstens één bewust moment |
| L6 | Geen autoplay | Hinderlijk | Speel af op klik |
| L7 | Geen trackers (Google Analytics, pixels) | Cookies vragen toestemming | Framer-statistieken zonder cookies |
| L8 | Geen ingesloten Google Maps of YouTube | Cookies | Kaartafbeelding met link naar Google Maps |
| L9 | Geen kaart die alleen als pdf bestaat | Slecht op gsm, slecht voor Google | Kaart als tekst op de pagina |
| L10 | Korte koppen (hoogstens 4 regels, liefst minder dan 14 woorden) | Leesbaar | Inkorten |
| L11 | Geen vaste knoppenbalk onderaan | Kick noemt dat "knopbalkjes" | Boeken in de header en in de hero |

## Beeld

| Code | Regel | Waarom | Zo los je het op |
|---|---|---|---|
| I1 | Geen Unsplash op klant- en conceptsites; op demo's met "Foto's: Unsplash" | Het moet hun zaak zijn | Foto's van de zaak zelf |
| I2 | Elke afbeelding een alt-attribuut | Toegankelijkheid | Beschrijf wat je ziet; leeg bij sier |
| I3 | Geen AI-beelden van de zaak, mensen of gerechten | Nep, en AI Act | Echte foto's, of vraag de eigenaar |
| I4 | Nooit het Google-logo | Merkrecht | Eigen nabootsing zonder logo |

## Regels en techniek

| Code | Regel |
|---|---|
| K1 | Concept: noindex op elke pagina en "Concept door Clipkamer" bovenaan |
| K2 | Concept: geen invoervelden behalve het codeveld |
| K3 | Klant- en studiosite: ondernemingsnummer (KBO of KVK) op de pagina |
| K4 | Klant- en conceptsite: klikbaar telefoonnummer |
| K5 | Klant- en conceptsite: openingsuren als tekst |
| K6 | `lang` op `<html>` |
| K7 | Viewport-meta |
| K8 | Een `<title>` |
| K9 | Animatie of overgang alleen met `prefers-reduced-motion` |
| K10 | Focus nooit weghalen zonder `:focus-visible` |

## Mensencheck (niet te automatiseren)

Kick vinkt deze af voor elke oplevering:

- [ ] **Eén oogopslag.** Op de eerste blik, op 390 px: welke zaak, wat ze doen, waar, en een knop om te boeken of te bellen.
- [ ] **Hun zaak, hun foto.** De hero toont de zaak én de dienst in één beeld (de bakker in zijn bakkerij, niet een los brood).
- [ ] **Het identiteitsstuk.** Eén ding dat alleen deze zaak heeft (logo, gevel, kleur, een gerecht, hun eigen zin) staat groot.
- [ ] **Concreet.** Elke alinea bevat iets dat alleen voor deze zaak klopt: een naam, een gerecht, een straat, een uur.
- [ ] **Hun woorden.** Teksten komen uit hun eigen site, kaart of profiel; wij herschrijven, wij verzinnen niets.
- [ ] **Eén gedurfd ding.** De rest van de pagina is rustig.
- [ ] **Afwisseling.** Secties verschillen in breedte, achtergrond of uitlijning; niet vijf keer hetzelfde blok.
- [ ] **Vergeleken.** Naast vijf echte topsites uit dezelfde branche gelegd (zie de branche-playbook). Valt hij weg, dan is hij niet goed genoeg.
- [ ] **Hardop gelezen.** Klinkt het als de eigenaar, of als een folder? Folder: herschrijven.
- [ ] **Schermafbeeldingen.** Live gecontroleerd op 1440 en 390 px, ook gescrold, zonder overlappingen.
