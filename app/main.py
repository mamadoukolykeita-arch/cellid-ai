"""Application web CELL-ID AI (FastAPI + Jinja2 + MySQL)."""
from __future__ import annotations

import json
import re
import threading
import time
from collections import deque
from contextlib import asynccontextmanager
from datetime import datetime

from fastapi import Depends, FastAPI, HTTPException, Request, status
from fastapi.responses import HTMLResponse, JSONResponse, RedirectResponse, Response
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from sqlalchemy import func, select, true
from sqlalchemy.orm import Session, selectinload
from starlette.middleware.sessions import SessionMiddleware

from cellid.analysis import VERDICT_FR, compare
from cellid.loci import LOCI, NAMES
from cellid.simulate import LABEL_FR

from .config import RESULTS_DIR, STATIC_DIR, TEMPLATES_DIR, settings
from .database import Base, SessionLocal, engine, get_db
from .models import (
    Analyse,
    Echantillon,
    Genotype,
    Individu,
    JournalAudit,
    Locus,
    Profil,
    Utilisateur,
)
from .security import (
    authenticate,
    check_csrf,
    csrf_token,
    get_current_user,
    hash_password,
    require_api_token,
    require_user,
)
from .services.analysis_service import (
    VERDICT_COLORS,
    get_freqs,
    load_analysis,
    profile_genotypes,
    profile_quality,
    run_analysis,
)
from .services.frequencies import available_populations, dataset_summary, load_frequencies
from .services.reports import build_analysis_pdf
from .services.seed import (
    DEMO_EMAIL,
    DEMO_PASSWORD,
    create_profile,
    parse_profile_string,
    seed_all,
)


@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(engine)
    with SessionLocal() as db:
        seed_all(db)
    yield


app = FastAPI(
    title="CELL-ID AI",
    description="Plateforme de vérification de concordance génétique entre profils STR.",
    version=settings.app_version,
    lifespan=lifespan,
)
app.add_middleware(
    SessionMiddleware,
    secret_key=settings.secret_key,
    session_cookie=settings.session_cookie,
    max_age=14 * 24 * 3600,
    same_site="lax",
    https_only=settings.cookie_secure,
)
app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")
templates = Jinja2Templates(directory=str(TEMPLATES_DIR))

# ---------------------------------------------------------------------------
# Sécurité transverse : en-têtes, taille de requête, limitation de débit
# ---------------------------------------------------------------------------
_RATE_LOCK = threading.Lock()
_RATE_HITS: dict[str, deque[float]] = {}

CSP = (
    "default-src 'self'; "
    "style-src 'self' 'unsafe-inline' https://cdn.jsdelivr.net; "
    "script-src 'self' https://cdn.jsdelivr.net; "
    "img-src 'self' data:; "
    "font-src 'self' https://cdn.jsdelivr.net; "
    "connect-src 'self'; "
    "frame-ancestors 'none'; base-uri 'self'; form-action 'self'"
)


def _rate_limited(key: str, limit: int, window: int) -> bool:
    """Fenêtre glissante en mémoire : True si la limite est dépassée."""
    now = time.monotonic()
    with _RATE_LOCK:
        hits = _RATE_HITS.setdefault(key, deque())
        while hits and now - hits[0] > window:
            hits.popleft()
        if len(hits) >= limit:
            return True
        hits.append(now)
        return False


def _client_ip(request: Request) -> str:
    forwarded = request.headers.get("x-forwarded-for", "")
    if forwarded:
        return forwarded.split(",")[0].strip()
    return request.client.host if request.client else "inconnu"


@app.middleware("http")
async def security_middleware(request: Request, call_next):
    length = request.headers.get("content-length")
    if length and length.isdigit() and int(length) > settings.max_request_bytes:
        return JSONResponse({"detail": "Requête trop volumineuse."}, status_code=413)
    response = await call_next(request)
    response.headers.setdefault("X-Content-Type-Options", "nosniff")
    response.headers.setdefault("X-Frame-Options", "DENY")
    response.headers.setdefault("Referrer-Policy", "strict-origin-when-cross-origin")
    response.headers.setdefault("Permissions-Policy", "geolocation=(), microphone=(), camera=()")
    response.headers.setdefault("Content-Security-Policy", CSP)
    if request.url.scheme == "https":
        response.headers.setdefault("Strict-Transport-Security", "max-age=31536000; includeSubDomains")
    return response


# ---------------------------------------------------------------------------
# Helpers de rendu / session
# ---------------------------------------------------------------------------
def flash(request: Request, message: str, level: str = "success") -> None:
    items = request.session.get("flash", [])
    items.append({"message": message, "level": level})
    request.session["flash"] = items


def pop_flash(request: Request) -> list:
    return request.session.pop("flash", [])


def ctx(request: Request, user: Utilisateur | None, **kwargs) -> dict:
    base = {
        "request": request,
        "user": user,
        "settings": settings,
        "csrf_token": csrf_token(request),
        "flash": pop_flash(request),
        "verdict_fr": VERDICT_FR,
        "verdict_colors": VERDICT_COLORS,
        "now": datetime.now(),
    }
    base.update(kwargs)
    return base


def render(request: Request, name: str, user: Utilisateur | None, **kwargs) -> HTMLResponse:
    return templates.TemplateResponse(request, name, ctx(request, user, **kwargs))


def redirect(url: str, code: int = status.HTTP_303_SEE_OTHER) -> RedirectResponse:
    return RedirectResponse(url, status_code=code)


def validate_email(email: str) -> bool:
    return bool(re.fullmatch(r"[^@\s]+@[^@\s]+\.[A-Za-z]{2,}", email or ""))


def is_admin(user: Utilisateur) -> bool:
    return user.role == "administrateur"


def own_profiles(user: Utilisateur):
    """Filtre SQL : un utilisateur ne voit que ses profils, l'admin voit tout."""
    return true() if is_admin(user) else Profil.importe_par == user.id


def own_analyses(user: Utilisateur):
    return true() if is_admin(user) else Analyse.utilisateur_id == user.id


def can_access_profile(profil: Profil, user: Utilisateur) -> bool:
    return is_admin(user) or profil.importe_par == user.id


def can_access_analysis(analyse: Analyse, user: Utilisateur) -> bool:
    return is_admin(user) or analyse.utilisateur_id == user.id


# ---------------------------------------------------------------------------
# Pages publiques
# ---------------------------------------------------------------------------
@app.get("/", response_class=HTMLResponse)
def home(request: Request, db: Session = Depends(get_db)):
    user = get_current_user(request, db)
    if user:
        return redirect("/dashboard")
    return render(request, "index.html", None)


@app.get("/login", response_class=HTMLResponse)
def login_page(request: Request, db: Session = Depends(get_db)):
    if get_current_user(request, db):
        return redirect("/dashboard")
    return render(request, "login.html", None, next=request.query_params.get("next", "/dashboard"))


@app.post("/login")
async def login(request: Request, db: Session = Depends(get_db)):
    form = await request.form()
    check_csrf(request, form.get("csrf_token"))
    if _rate_limited(
        f"login:{_client_ip(request)}", settings.login_max_attempts, settings.login_window_seconds
    ):
        flash(request, "Trop de tentatives. Réessayez dans quelques minutes.", "danger")
        return redirect("/login")
    email = (form.get("email") or "").strip().lower()
    password = form.get("password") or ""
    nxt = form.get("next") or "/dashboard"
    if not nxt.startswith("/"):
        nxt = "/dashboard"
    user = authenticate(db, email, password)
    if user is None:
        flash(request, "E-mail ou mot de passe incorrect.", "danger")
        return redirect("/login")
    request.session["user_id"] = user.id
    request.session.pop("csrf", None)
    db.add(JournalAudit(utilisateur_id=user.id, action="connexion", details=f"depuis {request.client.host if request.client else '?'}"))
    db.commit()
    flash(request, f"Bienvenue, {user.nom}.")
    return redirect(nxt)


@app.get("/register", response_class=HTMLResponse)
def register_page(request: Request, db: Session = Depends(get_db)):
    if get_current_user(request, db):
        return redirect("/dashboard")
    return render(request, "register.html", None)


@app.post("/register")
async def register(request: Request, db: Session = Depends(get_db)):
    form = await request.form()
    check_csrf(request, form.get("csrf_token"))
    nom = (form.get("nom") or "").strip()
    email = (form.get("email") or "").strip().lower()
    password = form.get("password") or ""
    if len(nom) < 2 or not validate_email(email) or len(password) < 8:
        flash(request, "Nom (2+), e-mail valide et mot de passe de 8 caractères minimum requis.", "danger")
        return redirect("/register")
    if db.scalar(select(Utilisateur).where(Utilisateur.email == email)):
        flash(request, "Cet e-mail est déjà utilisé.", "danger")
        return redirect("/register")
    user = Utilisateur(nom=nom, email=email, mot_de_passe_hash=hash_password(password))
    db.add(user)
    db.commit()
    db.refresh(user)
    request.session["user_id"] = user.id
    flash(request, "Compte créé. Bienvenue dans CELL-ID AI.")
    return redirect("/dashboard")


@app.get("/logout")
def logout(request: Request, db: Session = Depends(get_db)):
    user = get_current_user(request, db)
    if user:
        db.add(JournalAudit(utilisateur_id=user.id, action="deconnexion"))
        db.commit()
    request.session.clear()
    return redirect("/")


@app.get("/health")
def health():
    return {"status": "ok", "app": settings.app_name, "version": settings.app_version}


# ---------------------------------------------------------------------------
# Tableau de bord
# ---------------------------------------------------------------------------
@app.get("/dashboard", response_class=HTMLResponse)
def dashboard(request: Request, user: Utilisateur = Depends(require_user), db: Session = Depends(get_db)):
    pf = own_profiles(user)
    af = own_analyses(user)
    nb_profils = db.scalar(select(func.count(Profil.id)).where(pf)) or 0
    nb_analyses = db.scalar(select(func.count(Analyse.id)).where(af)) or 0
    nb_loci = db.scalar(select(func.count(Locus.id))) or 0
    recentes = db.scalars(
        select(Analyse)
        .options(selectinload(Analyse.profil_a), selectinload(Analyse.profil_b))
        .where(af)
        .order_by(Analyse.cree_le.desc())
        .limit(6)
    ).all()
    dist = dict(
        db.execute(
            select(Analyse.verdict, func.count(Analyse.id)).where(af).group_by(Analyse.verdict)
        ).all()
    )
    return render(
        request,
        "dashboard.html",
        user,
        nb_profils=nb_profils,
        nb_analyses=nb_analyses,
        nb_loci=nb_loci,
        recentes=recentes,
        dist=dist,
        summary=dataset_summary(db),
    )


# ---------------------------------------------------------------------------
# Profils
# ---------------------------------------------------------------------------
@app.get("/profiles", response_class=HTMLResponse)
def profiles_list(
    request: Request,
    q: str = "",
    user: Utilisateur = Depends(require_user),
    db: Session = Depends(get_db),
):
    stmt = (
        select(Profil)
        .options(
            selectinload(Profil.genotypes).selectinload(Genotype.locus),
            selectinload(Profil.echantillon).selectinload(Echantillon.individu),
        )
        .where(own_profiles(user))
        .order_by(Profil.cree_le.desc())
    )
    if q.strip():
        like = f"%{q.strip()}%"
        stmt = stmt.join(Profil.echantillon).join(Echantillon.individu).where(
            (Profil.nom.ilike(like)) | (Individu.code_anonyme.ilike(like))
        )
    profils = db.scalars(stmt).all()
    return render(request, "profiles/list.html", user, profils=profils, q=q)


@app.get("/profiles/new", response_class=HTMLResponse)
def profile_new(
    request: Request,
    demo: str = "",
    user: Utilisateur = Depends(require_user),
    db: Session = Depends(get_db),
):
    prefill = None
    if demo:
        freqs = get_freqs(db, settings.default_population)
        import numpy as np

        rng = np.random.default_rng()
        prefill = {
            loc: "/".join(
                str(int(x) if float(x).is_integer() else x)
                for x in sorted(
                    rng.choice(
                        np.array(sorted(freqs[loc])),
                        size=2,
                        p=np.array([freqs[loc][a] for a in sorted(freqs[loc])])
                        / sum(freqs[loc].values()),
                    )
                )
            )
            for loc in NAMES
        }
    return render(
        request,
        "profiles/new.html",
        user,
        loci=LOCI,
        names=NAMES,
        prefill=prefill,
        populations=available_populations(db),
        default_population=settings.default_population,
    )


@app.post("/profiles")
async def profile_create(
    request: Request,
    user: Utilisateur = Depends(require_user),
    db: Session = Depends(get_db),
):
    form = await request.form()
    check_csrf(request, form.get("csrf_token"))
    code = (form.get("code_anonyme") or "").strip()
    nom = (form.get("nom") or "").strip()
    tissu = form.get("type_tissu") or "joue"
    origine = form.get("origine") or "synthetique"
    if not code or not nom:
        flash(request, "Le code anonyme et le nom du profil sont obligatoires.", "danger")
        return redirect("/profiles/new")
    genotypes = {loc: (form.get(f"loc_{loc}") or "-").strip() for loc in NAMES}
    if not any(parse_profile_string(v)[0] is not None for v in genotypes.values()):
        flash(request, "Au moins un locus lisible est nécessaire.", "danger")
        return redirect("/profiles/new")
    profil = create_profile(
        db,
        code_anonyme=code,
        nom=nom,
        type_tissu=tissu,
        genotypes=genotypes,
        user_id=user.id,
        origine=origine,
    )
    db.add(JournalAudit(utilisateur_id=user.id, action="creation_profil", details=f"profil #{profil.id}"))
    db.commit()
    flash(request, f"Profil « {profil.nom} » enregistré (#{profil.id}).")
    return redirect(f"/profiles/{profil.id}")


@app.get("/profiles/{profil_id}", response_class=HTMLResponse)
def profile_detail(
    profil_id: int,
    request: Request,
    user: Utilisateur = Depends(require_user),
    db: Session = Depends(get_db),
):
    profil = db.scalar(
        select(Profil)
        .options(
            selectinload(Profil.genotypes).selectinload(Genotype.locus),
            selectinload(Profil.echantillon).selectinload(Echantillon.individu),
        )
        .where(Profil.id == profil_id)
    )
    if profil is None or not can_access_profile(profil, user):
        raise HTTPException(404, "Profil introuvable.")
    genotype_map = profile_genotypes(profil)
    return render(
        request,
        "profiles/detail.html",
        user,
        profil=profil,
        genotype_map=genotype_map,
        names=NAMES,
        quality=profile_quality(profil),
    )


@app.post("/profiles/{profil_id}/delete")
async def profile_delete(
    profil_id: int,
    request: Request,
    user: Utilisateur = Depends(require_user),
    db: Session = Depends(get_db),
):
    form = await request.form()
    check_csrf(request, form.get("csrf_token"))
    profil = db.get(Profil, profil_id)
    if profil is None or not can_access_profile(profil, user):
        flash(request, "Profil introuvable.", "danger")
        return redirect("/profiles")
    used = db.scalar(
        select(func.count(Analyse.id)).where(
            (Analyse.profil_a_id == profil_id) | (Analyse.profil_b_id == profil_id)
        )
    )
    if used:
        flash(request, "Suppression impossible : ce profil est utilisé par une analyse.", "warning")
        return redirect(f"/profiles/{profil_id}")
    nom = profil.nom
    db.delete(profil)
    db.add(JournalAudit(utilisateur_id=user.id, action="suppression_profil", details=f"profil #{profil_id}"))
    db.commit()
    flash(request, f"Profil « {nom} » supprimé.")
    return redirect("/profiles")


# ---------------------------------------------------------------------------
# Analyses
# ---------------------------------------------------------------------------
@app.get("/analyses", response_class=HTMLResponse)
def analyses_list(
    request: Request,
    user: Utilisateur = Depends(require_user),
    db: Session = Depends(get_db),
):
    analyses = db.scalars(
        select(Analyse)
        .options(selectinload(Analyse.profil_a), selectinload(Analyse.profil_b))
        .where(own_analyses(user))
        .order_by(Analyse.cree_le.desc())
    ).all()
    return render(request, "analyses/list.html", user, analyses=analyses)


@app.get("/analyses/new", response_class=HTMLResponse)
def analysis_new(
    request: Request,
    user: Utilisateur = Depends(require_user),
    db: Session = Depends(get_db),
    a: int | None = None,
    b: int | None = None,
):
    profils = db.scalars(
        select(Profil)
        .options(selectinload(Profil.echantillon).selectinload(Echantillon.individu))
        .where(own_profiles(user))
        .order_by(Profil.cree_le.desc())
    ).all()
    return render(
        request,
        "analyses/new.html",
        user,
        profils=profils,
        populations=available_populations(db),
        default_population=settings.default_population,
        selected_a=a,
        selected_b=b,
    )


@app.post("/analyses")
async def analysis_create(
    request: Request,
    user: Utilisateur = Depends(require_user),
    db: Session = Depends(get_db),
):
    form = await request.form()
    check_csrf(request, form.get("csrf_token"))
    try:
        a_id = int(form.get("profil_a") or 0)
        b_id = int(form.get("profil_b") or 0)
    except ValueError:
        flash(request, "Sélection de profils invalide.", "danger")
        return redirect("/analyses/new")
    population = form.get("population") or settings.default_population
    if population not in available_populations(db):
        flash(request, "Population inconnue.", "danger")
        return redirect("/analyses/new")
    if a_id == b_id:
        flash(request, "Choisissez deux profils différents.", "danger")
        return redirect("/analyses/new")
    pa, pb = db.get(Profil, a_id), db.get(Profil, b_id)
    if not pa or not pb or not can_access_profile(pa, user) or not can_access_profile(pb, user):
        flash(request, "Profil introuvable.", "danger")
        return redirect("/analyses/new")
    analyse = run_analysis(db, pa, pb, user.id, population)
    db.add(JournalAudit(utilisateur_id=user.id, action="analyse", details=f"analyse #{analyse.id}"))
    db.commit()
    flash(request, "Analyse effectuée avec succès.")
    return redirect(f"/analyses/{analyse.id}")


@app.get("/analyses/{analyse_id}", response_class=HTMLResponse)
def analysis_detail(
    analyse_id: int,
    request: Request,
    user: Utilisateur = Depends(require_user),
    db: Session = Depends(get_db),
):
    analyse = load_analysis(db, analyse_id)
    if analyse is None or not can_access_analysis(analyse, user):
        raise HTTPException(404, "Analyse introuvable.")
    rows = sorted(analyse.resultats, key=lambda r: r.locus_id)
    max_abs = max([abs(float(r.log10_lr)) for r in rows] + [1.0])
    return render(
        request,
        "analyses/detail.html",
        user,
        analyse=analyse,
        rows=rows,
        max_abs=max_abs,
        ia_label=LABEL_FR,
        status_fr={
            "concordant": "Concordant",
            "compatible": "Compatible",
            "divergent": "Divergent",
            "mixte": "Mixte",
            "sans_donnee": "Sans donnée",
        },
    )


@app.get("/analyses/{analyse_id}/report.pdf")
def analysis_pdf(
    analyse_id: int,
    user: Utilisateur = Depends(require_user),
    db: Session = Depends(get_db),
):
    analyse = load_analysis(db, analyse_id)
    if analyse is None or not can_access_analysis(analyse, user):
        raise HTTPException(404, "Analyse introuvable.")
    pdf = build_analysis_pdf(analyse)
    return Response(
        content=pdf,
        media_type="application/pdf",
        headers={"Content-Disposition": f'inline; filename="cellid-analyse-{analyse_id}.pdf"'},
    )


# ---------------------------------------------------------------------------
# API JSON (documentée automatiquement sur /docs)
# ---------------------------------------------------------------------------
@app.get("/api/loci")
def api_loci(db: Session = Depends(get_db)):
    loci = db.scalars(select(Locus).order_by(Locus.nom)).all()
    return [
        {"nom": l.nom, "chromosome": l.chromosome, "allele_min": float(l.allele_min), "allele_max": float(l.allele_max)}
        for l in loci
    ]


@app.get("/api/populations")
def api_populations(db: Session = Depends(get_db)):
    return available_populations(db)


@app.post("/api/analyze")
async def api_analyze(
    request: Request,
    db: Session = Depends(get_db),
    _: None = Depends(require_api_token),
):
    if _rate_limited(f"api:{_client_ip(request)}", 60, 60):
        raise HTTPException(429, "Trop de requêtes, réessayez dans une minute.")
    try:
        payload = await request.json()
    except ValueError:
        raise HTTPException(422, "Corps JSON invalide.") from None
    a = payload.get("profil_a") or []
    b = payload.get("profil_b") or []
    population = payload.get("population") or settings.default_population
    if len(a) != len(NAMES) or len(b) != len(NAMES):
        raise HTTPException(422, f"Fournir exactement {len(NAMES)} valeurs par profil, dans l'ordre des loci.")
    if population not in available_populations(db):
        raise HTTPException(422, "Population inconnue.")
    freqs = get_freqs(db, population)
    res = compare(a, b, freqs)
    res.pop("rows", None)
    return JSONResponse(res)


@app.get("/api/metrics")
def api_metrics():
    """Métriques du module IA.

    Priorité à ``metrics_real.json`` (fréquences réelles norSTR, test externe
    Norvège) ; repli sur ``metrics.json`` pour les anciennes installations.
    """
    for name in ("metrics_real.json", "metrics.json"):
        path = RESULTS_DIR / name
        if path.exists():
            data = json.loads(path.read_text(encoding="utf-8"))
            if isinstance(data, dict):
                data.setdefault("source", name)
            return data
    raise HTTPException(404, "Métriques non générées.")
