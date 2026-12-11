"""Tests d'intégration de l'application web (base SQLite isolée)."""
import re

import pytest
from fastapi.testclient import TestClient

from app.main import app


@pytest.fixture(scope="module")
def client():
    with TestClient(app) as c:
        yield c


def _csrf(html: str) -> str:
    match = re.search(r'name="csrf_token" value="([^"]+)"', html)
    assert match, "Jeton CSRF absent du formulaire"
    return match.group(1)


def _login(client: TestClient) -> None:
    client.get("/logout")
    page = client.get("/login")
    token = _csrf(page.text)
    response = client.post(
        "/login",
        data={"csrf_token": token, "email": "demo@cellid.ai", "password": "demo1234", "next": "/dashboard"},
        follow_redirects=False,
    )
    assert response.status_code == 303
    assert response.headers["location"] == "/dashboard"


def test_health(client):
    body = client.get("/health").json()
    assert body["status"] == "ok"
    assert body["app"] == "CELL-ID AI"


def test_landing_page(client):
    response = client.get("/")
    assert response.status_code == 200
    assert "CELL-ID AI" in response.text
    assert "demo@cellid.ai" in response.text


def test_protected_page_redirects_to_login(client):
    response = client.get("/dashboard", follow_redirects=False)
    assert response.status_code == 303
    assert response.headers["location"].startswith("/login")


def test_login_and_dashboard(client):
    _login(client)
    dashboard = client.get("/dashboard")
    assert dashboard.status_code == 200
    assert "Tableau de bord" in dashboard.text


def test_api_loci_contains_20_codis(client):
    loci = client.get("/api/loci").json()
    assert len(loci) == 20
    names = {l["nom"] for l in loci}
    assert {"D3S1358", "vWA", "FGA", "TH01", "D21S11"} <= names


def test_api_analyze_identical_profiles(client):
    identical = ["13/15"] * 20
    response = client.post("/api/analyze", json={"profil_a": identical, "profil_b": identical})
    assert response.status_code == 200
    body = response.json()
    assert body["n"] == 20
    assert body["mismatch"] == 0
    assert body["verdict"] == "strong"
    assert body["log10_lr"] > 0


def test_api_analyze_different_profiles_is_negative(client):
    a = ["13/15"] * 20
    b = ["12/16"] * 20
    body = client.post("/api/analyze", json={"profil_a": a, "profil_b": b}).json()
    assert body["verdict"] == "exclusion"
    assert body["log10_lr"] < 0, "Une exclusion doit produire un LR négatif"


def test_create_and_delete_profile(client):
    _login(client)
    page = client.get("/profiles/new")
    token = _csrf(page.text)
    data = {
        "csrf_token": token,
        "code_anonyme": "TEST-001",
        "nom": "Profil de test",
        "type_tissu": "joue",
        "origine": "synthetique",
    }
    for locus in [
        "D3S1358", "vWA", "FGA", "D8S1179", "D21S11", "D18S51", "D5S818", "D13S317",
        "D7S820", "CSF1PO", "TPOX", "TH01", "D16S539", "D2S1338", "D19S433", "D12S391",
        "D1S1656", "D2S441", "D10S1248", "D22S1045",
    ]:
        data[f"loc_{locus}"] = "13/15"
    response = client.post("/profiles", data=data, follow_redirects=False)
    assert response.status_code == 303
    location = response.headers["location"]
    detail = client.get(location)
    assert detail.status_code == 200
    assert "Profil de test" in detail.text


def test_full_analysis_flow_and_pdf(client):
    _login(client)
    page = client.get("/analyses/new")
    token = _csrf(page.text)
    response = client.post(
        "/analyses",
        data={
            "csrf_token": token,
            "profil_a": "1",
            "profil_b": "2",
            "population": "Europe (norSTR 2023)",
        },
        follow_redirects=False,
    )
    assert response.status_code == 303
    location = response.headers["location"]
    detail = client.get(location)
    assert detail.status_code == 200
    assert "Module IA" in detail.text
    pdf = client.get(f"{location}/report.pdf")
    assert pdf.status_code == 200
    assert pdf.headers["content-type"] == "application/pdf"
    assert pdf.content.startswith(b"%PDF")
