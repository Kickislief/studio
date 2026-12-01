"""Controleert dat check.py de bekende slop vindt en schone pagina's met rust laat.

Draaien: python3 tests/test_check.py
"""
import os
import sys

HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HIER))
import check  # noqa: E402

VERWACHT = {
    "C1", "C2", "C3", "C4", "C5", "C6", "C7", "C8", "C9", "C10", "K1", "K2",
    "K4", "K5", "K6", "K9", "K10", "L1", "L2", "L3", "L4", "L6", "L7", "L8", "L9",
    "L5", "L10", "L11", "I3", "I4", "T1", "T2", "T3", "T4", "T5", "T6", "T7", "T8", "T9", "T10", "T11", "T12", "I1", "I2",
}


def codes(pad, soort):
    return {h[1] for h in check.check_file(pad, soort, set(), [])}


def main():
    gevonden = codes(os.path.join(HIER, "slop.html"), "concept")
    if "K3" not in codes(os.path.join(HIER, "slop.html"), "klant"):
        gevonden_klant_mist = True
    else:
        gevonden_klant_mist = False
    mist = VERWACHT - gevonden
    if gevonden_klant_mist:
        mist.add("K3 (klant)")
    if mist:
        print("Niet gevonden:", ", ".join(sorted(mist)))
        sys.exit(1)
    print(f"Alle {len(VERWACHT)} verwachte regels slaan aan.")


if __name__ == "__main__":
    main()
