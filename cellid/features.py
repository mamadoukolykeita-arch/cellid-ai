"""Transformation d'une analyse en vecteur de variables pour le module IA."""
import numpy as np
from .analysis import compare

FEATURES = ["n_compared", "mismatch", "partial", "mixture", "nodata", "mismatch_rate", "partial_rate",
            "mixture_rate", "log10_lr", "lr_per_locus", "mean_ibs", "z_ibs", "kin_ratio"]

def vector(res):
    n = max(1, res["n"])
    share = sum(1 for r in res["rows"] if r["status"] in ("match", "partial", "mixture"))
    return [res["n"], res["mismatch"], res["partial"], res["mixture"], res["nodata"], res["mismatch"] / n,
            res["partial"] / n, res["mixture"] / n, res["log10_lr"], res["log10_lr"] / n,
            res["mean_ibs"] if res["mean_ibs"] is not None else 0.0, res["z"] if res["z"] is not None else 0.0,
            share / n]

def featurize(data, freqs):
    """data : liste (A, B, label) -> (X, y, résultats d'analyse)."""
    res = [compare(a, b, freqs) for a, b, _ in data]
    return np.array([vector(r) for r in res]), np.array([d[2] for d in data]), res
