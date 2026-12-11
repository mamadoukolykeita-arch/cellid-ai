"""Deux simulateurs de paires de profils.

Simulateur A ("interne") : modèle simple, utilisé pour l'ENTRAÎNEMENT.
Simulateur B ("externe") : modèle plus réaliste (hauteurs de pics, dégradation selon la taille des
allèles, seuil de détection, allèles parasites, mélanges partiellement détectés, autre population).
Tester un modèle entraîné sur A avec des données de B évite la circularité d'un test sur les
mêmes données que celles du simulateur d'entraînement.
"""
import numpy as np
from .loci import NAMES, RANGE

CLASSES = ["same", "degraded", "mutation", "different", "parent_child", "contaminated"]
LABEL_FR = {"same": "Même personne", "degraded": "Même personne (ADN dégradé)", "mutation": "Même personne (mutation)",
            "different": "Personnes différentes", "parent_child": "Parent-enfant", "contaminated": "Échantillon contaminé"}

def _pick(f, rng, size=None):
    al, p = _pf(f)
    return rng.choice(al, size=size, p=p)

def _draw(freqs, rng):
    return [tuple(_pick(freqs[l], rng, 2)) for l in NAMES]

_pf_cache = {}
def _pf(f):
    k = id(f)
    if k not in _pf_cache:
        al = np.array(sorted(f)); p = np.array([f[a] for a in al]); _pf_cache[k] = (al, p / p.sum())
    return _pf_cache[k]

def fmt(g):
    return "/".join(str(int(x)) if float(x).is_integer() else str(x) for x in sorted(g))

# ---------------- Simulateur A ----------------
def sim_a(label, freqs, rng):
    A = _draw(freqs, rng)
    if label == "same":
        B = [tuple(g) for g in A]
        return [fmt(g) for g in A], [fmt(g) for g in B]
    if label == "different":
        return [fmt(g) for g in A], [fmt(g) for g in _draw(freqs, rng)]
    if label == "mutation":
        B = [list(g) for g in A]; k = rng.integers(20); B[k][0] += rng.choice([-1, 1])
        return [fmt(g) for g in A], [fmt(g) for g in B]
    if label == "parent_child":
        B = [(g[rng.integers(2)], _pick(freqs[NAMES[i]], rng)) for i, g in enumerate(A)]
        return [fmt(g) for g in A], [fmt(g) for g in B]
    if label == "contaminated":
        C = _draw(freqs, rng)
        return [fmt(g) for g in A], ["/".join(str(int(x)) for x in sorted(set(a) | set(c))) for a, c in zip(A, C)]
    if label == "degraded":
        out = []
        for g in A:
            u = rng.random()
            if u < .06: out.append("-")
            elif g[0] != g[1] and u < .30: out.append(f"{int(g[rng.integers(2)])}/-")
            else: out.append(fmt(g))
        return [fmt(g) for g in A], out
    raise ValueError(label)

# ---------------- Simulateur B ----------------
THRESH, HOM_RFU = 120.0, 480.0     # seuil de détection et seuil "homozygote sûr" (RFU)

def perturbed_population(freqs, rng, conc=150):
    """Autre population : fréquences tirées d'une loi de Dirichlet autour du modèle."""
    out = {}
    for loc, f in freqs.items():
        al = sorted(f); p = np.array([f[a] for a in al])
        q = rng.dirichlet(p * conc + 0.5)
        out[loc] = {a: float(x) for a, x in zip(al, q)}
    return out

def _observe(contribs, loc, rng, quality, deg, dropin=0.01):
    """contribs : liste (allèle, poids de copie). Retourne le génotype observé (texte)."""
    lo, hi = RANGE[loc]; peaks = {}
    for a, w in contribs:
        s = (a - lo) / max(1, hi - lo)
        h = 1000.0 * quality * w * np.exp(-deg * s) * rng.lognormal(0, 0.25)
        peaks[a] = peaks.get(a, 0.0) + h
    if rng.random() < dropin:                                   # allèle parasite (drop-in)
        x = float(rng.integers(lo, hi + 1)); peaks[x] = peaks.get(x, 0.0) + THRESH * (1 + rng.random())
    det = sorted(a for a, h in peaks.items() if h >= THRESH)
    if not det: return "-"
    if len(det) == 1:
        a = det[0]
        return f"{int(a)}/{int(a)}" if peaks[a] >= HOM_RFU else f"{int(a)}/-"   # homozygote probable ou dropout
    return "/".join(str(int(a)) for a in det)

def _contribs(truth, weight=1.0):
    return [(float(a), weight / 2) for a in truth]

def sim_b(label, freqs, rng):
    A = _draw(freqs, rng)
    qa = rng.lognormal(0, 0.15); da = rng.uniform(0, 0.4)          # échantillon A (joue) : bonne qualité
    qb, db = rng.lognormal(0, 0.3), rng.uniform(0, 0.8)            # échantillon B : qualité variable
    truthB = [tuple(g) for g in A]
    if label == "degraded": qb, db = rng.uniform(.25, .6), rng.uniform(1.5, 3.0)
    elif label == "different": truthB = _draw(freqs, rng)
    elif label == "parent_child": truthB = [(g[rng.integers(2)], _pick(freqs[NAMES[i]], rng)) for i, g in enumerate(A)]
    elif label == "mutation":
        t = [list(g) for g in A]; k = rng.integers(20)
        t[k][rng.integers(2)] += rng.choice([-1, 1]) if rng.random() < .9 else rng.choice([-2, 2]); truthB = [tuple(g) for g in t]
    r = rng.uniform(.25, .6); C = _draw(freqs, rng) if label == "contaminated" else None
    Sa, Sb = [], []
    for i, loc in enumerate(NAMES):
        Sa.append(_observe(_contribs(A[i]), loc, rng, qa, da))
        cb = _contribs(truthB[i], 1 - r) + _contribs(C[i], r) if C else _contribs(truthB[i])
        Sb.append(_observe(cb, loc, rng, qb, db))
    return Sa, Sb

def make_dataset(sim, freqs, n_per_class, seed):
    rng = np.random.default_rng(seed); data = []
    for lab in CLASSES:
        for _ in range(n_per_class):
            a, b = sim(lab, freqs, rng); data.append((a, b, lab))
    return data
