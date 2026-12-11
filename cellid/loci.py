"""Référentiel des 20 loci CODIS et fréquences alléliques.

IMPORTANT : sans accès aux tables officielles, les fréquences sont MODÉLISÉES (courbe en cloche
sur la plage d'allèles publiée). Pour un travail sérieux, remplacer par une table réelle
(par ex. NIST STRBase) avec load_frequencies_csv().
"""
import csv, math

# (nom, chromosome, allèle min, allèle max)
LOCI = [("D3S1358",3,12,19),("vWA",12,11,21),("FGA",4,17,30),("D8S1179",8,8,19),("D21S11",21,24,38),
        ("D18S51",18,9,26),("D5S818",5,7,16),("D13S317",13,8,15),("D7S820",7,6,14),("CSF1PO",5,6,15),
        ("TPOX",2,6,13),("TH01",11,5,11),("D16S539",16,5,15),("D2S1338",2,15,28),("D19S433",19,9,17),
        ("D12S391",12,14,27),("D1S1656",1,9,18),("D2S441",2,9,16),("D10S1248",10,8,18),("D22S1045",22,8,19)]
NAMES = [l[0] for l in LOCI]
RANGE = {n: (lo, hi) for n, _, lo, hi in LOCI}

def model_frequencies():
    """Fréquences modélisées : gaussienne centrée sur la plage + petit plancher, normalisée."""
    out = {}
    for n, _, lo, hi in LOCI:
        m, s = (lo + hi) / 2, (hi - lo) / 4.5
        w = {float(k): math.exp(-((k - m) ** 2) / (2 * s * s)) + 0.02 for k in range(lo, hi + 1)}
        t = sum(w.values())
        out[n] = {k: v / t for k, v in w.items()}
    return out

def load_frequencies_csv(path):
    """Charge un CSV 'locus,allele,frequency' (ex. export NIST) et renormalise chaque locus."""
    out = {}
    with open(path, newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            out.setdefault(r["locus"], {})[float(r["allele"])] = float(r["frequency"])
    for n, d in out.items():
        t = sum(d.values())
        out[n] = {k: v / t for k, v in d.items()}
    return out
