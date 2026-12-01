# Geen slop

Controle die voorkomt dat een Clipkamer-site naar AI-sjabloon ruikt of een regel vergeet.

Gemaakt door [Clipkamer Studio](https://studio.clipkamer.eu): websites voor lokale zaken in Vlaanderen.

- `REGELS.md`: de volledige lijst, met per regel waarom en hoe je het oplost, plus de mensencheck.
- `check.py`: leest de HTML en CSS van een site en meldt wat niet mag. Alleen standaard-Python.
- `tests/`: een expres slordige pagina en een test die nagaat dat elke regel aanslaat.

## Gebruik

```
python3 check.py pad/naar/site --soort klant
python3 check.py pad/naar/index.html --soort concept
python3 check.py pad/naar/voorbeeld --soort demo
python3 check.py pad/naar/site --soort studio --alleen-fouten
```

Soorten: `studio` (onze eigen site), `concept` (privé voor een eigenaar), `klant` (live), `demo` (verzonnen voorbeeldzaak).

Een Framer-site controleer je op de gepubliceerde HTML: sla de pagina op (of haal hem op met `curl`) en draai de controle op dat bestand.

Bij Framer-HTML telt de controle het glaseffect (C9) niet, omdat Framer elk blok per schermbreedte herhaalt; beoordeel dat op de schermafbeeldingen.

Exitcode 1 als er fouten zijn. Een melding die terecht is maar bewust blijft, krijgt `slop-ok` met de reden in een commentaar op dezelfde regel.

## Test

```
python3 tests/test_check.py
```

## Wat het niet ziet

Of de foto de zaak en de dienst in één beeld vangt, of de tekst klinkt als de eigenaar, of de site opvalt naast vijf echte topsites. Dat is de mensencheck onderaan `REGELS.md`.
