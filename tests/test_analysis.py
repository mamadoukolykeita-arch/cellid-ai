"""Tests unitaires. Les valeurs de référence ont été calculées À LA MAIN (voir README)."""
import math
from cellid.loci import model_frequencies, NAMES
from cellid.analysis import r_het, r_hom, compare, parse

F = model_frequencies()

def test_lr_heterozygote_main():
    # p=0,10 ; q=0,20 ; theta=0,01
    # numérateur = 2 x (0,01+0,99x0,10) x (0,01+0,99x0,20) = 2 x 0,109 x 0,208 = 0,045344
    # dénominateur = (1,01)(1,02) = 1,0302 -> RMP = 0,0440147 -> log10(1/RMP) = 1,3564
    assert abs(-math.log10(r_het(0.10, 0.20)) - 1.3564) < 1e-3

def test_lr_homozygote_main():
    # p=0,10 : (0,02+0,099)(0,03+0,099)=0,119 x 0,129=0,015351 ; /1,0302 = 0,0149 -> log10 = 1,8268
    assert abs(-math.log10(r_hom(0.10)) - 1.8268) < 1e-3

def test_parse():
    assert parse("13/15")["set"] == [13.0, 15.0]
    assert parse("14")["al"] == [14.0, 14.0]          # homozygote
    assert parse("13/-")["part"] is True
    assert parse("-") is None

def test_profils_identiques():
    A = ["13/15"] * 20
    r = compare(A, list(A), F)
    assert r["mismatch"] == 0 and r["n"] == 20 and r["verdict"] == "strong"

def test_profils_tres_differents():
    A = ["13/15"] * 20; B = ["12/16"] * 20
    r = compare(A, B, F)
    assert r["mismatch"] == 20 and r["verdict"] == "exclusion"

def test_moins_de_8_loci():
    A = ["13/15"] * 5 + ["-"] * 15
    assert compare(A, list(A), F)["verdict"] == "insufficient"

def test_dropout_pas_exclusion():
    A = ["13/15"] * 20; B = ["13/-"] * 20
    r = compare(A, B, F)
    assert r["mismatch"] == 0 and r["partial"] == 20

def test_melange():
    A = ["13/15"] * 20; B = ["13/15/16"] * 20
    assert compare(A, B, F)["verdict"] == "mixed"
