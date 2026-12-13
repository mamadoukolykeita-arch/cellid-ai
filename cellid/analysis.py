"""Analyse de concordance entre deux profils STR (même logique que la démo web).

Format d'un génotype (texte) : "13/15", homozygote "14/14", allèle manquant "13/-", échec "-".
Statuts par locus : match, partial, mismatch, mixture, nodata.
"""
import math, re
import numpy as np
from .loci import NAMES

THETA = 0.01          # correction de sous-structure de Balding-Nichols
MIN_FREQ = 0.002      # fréquence plancher pour un allèle absent de la table
MIN_LOCI = 8          # sous ce seuil : données insuffisantes
MUTATION_RATE = 0.002  # taux de mutation germinale STR (ordre de grandeur usuel)

def parse(t):
    t = (t or "").strip()
    if not t:
        return None
    tk = [x for x in re.split(r"[/,;\s]+", t) if x]
    nums = [float(x) for x in tk if re.fullmatch(r"\d+(\.\d)?", x)]
    if not nums:
        return None
    part = len(nums) == 1 and any(x in ("-", "?") for x in tk)
    if len(nums) == 1 and not part:
        nums = nums * 2                       # "14" seul = homozygote
    return {"al": nums, "part": part, "set": sorted(set(nums))}

def _ms(x, y):
    """Taille de l'intersection de deux multi-ensembles d'allèles."""
    t, k = list(y), 0
    for v in x:
        if v in t:
            t.remove(v); k += 1
    return k

def _sub(x, y):
    return all(v in y["set"] for v in x["set"])

def r_hom(p, th=THETA):
    return (2*th + (1-th)*p) * (3*th + (1-th)*p) / ((1+th) * (1+2*th))

def r_het(p, q, th=THETA):
    return 2 * (th + (1-th)*p) * (th + (1-th)*q) / ((1+th) * (1+2*th))

def freq(freqs, locus, a):
    return freqs[locus].get(a, MIN_FREQ)


def _p_genotype(b, freqs, loc):
    """Probabilité du génotype B sous l'hypothèse Hd (personnes différentes)."""
    if len(b["set"]) == 1:
        p = freq(freqs, loc, b["set"][0])
        return p * p
    p, q = freq(freqs, loc, b["set"][0]), freq(freqs, loc, b["set"][1])
    return 2 * p * q


def _mismatch_log10_lr(a, b, freqs, loc):
    """Contribution d'un locus divergent.

    Sous Hp (même personne), une divergence exige une mutation (probabilité μ par
    allèle non partagé). Sous Hd, la probabilité est celle du génotype B dans la
    population. Le rapport est donc μ^k / P(B), souvent < 1 : une divergence est
    une preuve *négative*, ce qui manquait dans la version précédente.
    """
    shared = _ms(a["al"], b["al"])
    k = max(1, 2 - shared)
    p_b = max(_p_genotype(b, freqs, loc), 1e-12)
    return math.log10((MUTATION_RATE ** k) / p_b)


def _partial_mismatch_log10_lr(pt, freqs, loc):
    """Locus partiel incompatible : une mutation suffit face à la fréquence de l'allèle."""
    p = freq(freqs, loc, pt["set"][0])
    return math.log10(MUTATION_RATE / max(p, 1e-12))

_base_cache = {}
def baseline_ibs(freqs, n=300, seed=42):
    """Moyenne et écart-type du partage d'allèles entre paires de personnes NON apparentées simulées."""
    key = tuple((loc, tuple(sorted(dist.items()))) for loc, dist in sorted(freqs.items()))
    if key in _base_cache:
        return _base_cache[key]
    rng = np.random.default_rng(seed)
    cols = []
    for loc in NAMES:
        if loc not in freqs:
            continue
        al = np.array(sorted(freqs[loc])); p = np.array([freqs[loc][a] for a in al], dtype=float)
        p = p / p.sum()
        g = rng.choice(al, size=(n, 4), p=p)
        cols.append([_ms(sorted(r[:2]), sorted(r[2:])) for r in g])
    v = np.array(cols).mean(axis=0)
    _base_cache[key] = (float(v.mean()), float(v.std()) or 1e-9)
    return _base_cache[key]

def compare(A, B, freqs, theta=THETA):
    """Compare deux profils (listes de 20 textes) ; retourne un dictionnaire de résultats."""
    rows, lr = [], 0.0
    n = mm = mx = pa = nd = ibs_n = ibs_sum = 0
    kin = True
    for i, loc in enumerate(NAMES):
        a, b = parse(A[i]), parse(B[i])
        st, c, sh = "nodata", 0.0, None
        if loc not in freqs:
            # Locus absent de la table de population : exclu du calcul, jamais imputé.
            nd += 1
            rows.append({"locus": loc, "A": A[i], "B": B[i], "status": st, "log10_lr": c})
            continue
        if a is None or b is None:
            nd += 1
        else:
            n += 1
            if len(a["set"]) > 2 or len(b["set"]) > 2:
                if _sub(a, b) or _sub(b, a):
                    st, sh = "mixture", 1; mx += 1
                else:
                    st, sh = "mismatch", 0; mm += 1
                    c = math.log10(MUTATION_RATE)
            elif not a["part"] and not b["part"]:
                sh = _ms(a["al"], b["al"]); ibs_sum += sh; ibs_n += 1
                if a["set"] == b["set"]:
                    st = "match"
                    if len(a["set"]) == 1:
                        c = -math.log10(r_hom(freq(freqs, loc, a["set"][0]), theta))
                    else:
                        c = -math.log10(r_het(freq(freqs, loc, a["set"][0]), freq(freqs, loc, a["set"][1]), theta))
                else:
                    st = "mismatch"; mm += 1
                    c = _mismatch_log10_lr(a, b, freqs, loc)
            else:
                both = a["part"] and b["part"]
                pt, fu = (a, b) if a["part"] else (b, a)
                ok = a["set"][0] == b["set"][0] if both else _sub(pt, fu)
                if ok:
                    st, sh = "partial", 1; pa += 1
                    p = freq(freqs, loc, pt["set"][0]); c = -math.log10(1 - (1-p)**2)
                else:
                    st, sh = "mismatch", 0; mm += 1
                    c = _partial_mismatch_log10_lr(pt, freqs, loc)
            if sh < 1:
                kin = False
        lr += c
        rows.append({"locus": loc, "A": A[i], "B": B[i], "status": st, "log10_lr": c})
    dr = pa / max(1, n)
    m0, sd0 = baseline_ibs(freqs)
    mean_ibs = ibs_sum / ibs_n if ibs_n else None
    z = (mean_ibs - m0) / sd0 if mean_ibs is not None else None
    post = None
    if mm == 0 and n > 0:
        x = 10 ** min(lr, 300); post = 100 * x / (x + 1)
    if n < MIN_LOCI:
        code = "insufficient"
    elif mx >= 0.3 * n:
        code = "mixed"
    elif mm == 0 and lr >= 9:
        code = "strong"
    elif mm == 0:
        code = "probable"
    elif mm == 1 and lr >= 8:
        code = "one_divergence"
    elif mm >= 2 and kin:
        code = "kinship"
    else:
        code = "exclusion"
    return {"rows": rows, "n": n, "mismatch": mm, "mixture": mx, "partial": pa, "nodata": nd,
            "dropout_rate": dr, "log10_lr": lr, "posterior_pct": post, "mean_ibs": mean_ibs, "z": z,
            "kin_all": kin, "verdict": code}

VERDICT_FR = {
    "strong": "Concordance forte : origine commune compatible",
    "probable": "Concordance probable, pouvoir discriminant limité",
    "one_divergence": "Concordance avec une divergence : mutation ou erreur technique possible",
    "kinship": "Lien de parenté possible",
    "exclusion": "Exclusion : profils non concordants",
    "mixed": "Échantillon mixte : contamination probable",
    "insufficient": "Données insuffisantes pour conclure",
}

# Classifieur de référence à règles (sert de point de comparaison pour le module IA)
def rule_class(res):
    v = res["verdict"]
    if v == "mixed": return "contaminated"
    if v == "kinship": return "parent_child"
    if v == "exclusion": return "different"
    if v == "one_divergence": return "mutation"
    if v == "insufficient" or res["dropout_rate"] > 0.2: return "degraded"
    return "same"
