"""Génère le cahier des charges CELL-ID AI en DOCX et PDF.

Usage : .venv/bin/python scripts/generate_cdc.py
Sortie : docs/Cahier_des_charges_CELL-ID_AI.docx et .pdf
"""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
DOCS = ROOT / "docs"
DOCS.mkdir(exist_ok=True)

TITRE = "Cahier des charges"
SOUS_TITRE = "CELL-ID AI - Plateforme de vérification de concordance génétique STR"
VERSION = "Version 1.0"
DATE = "Décembre 2026"
AUTEUR = "Équipe projet CELL-ID AI"
DESTINATAIRE = "Jury de soutenance"

# ---------------------------------------------------------------------------
# Contenu structuré : blocs ("h1"|"h2"|"p"|"bullets"|"table"|"pagebreak")
# ---------------------------------------------------------------------------
CONTENU: list[tuple] = [
    ("h1", "1. Contexte et présentation du projet"),
    ("p", "CELL-ID AI est une plateforme logicielle destinée à vérifier la concordance génétique entre deux profils STR (Short Tandem Repeats) issus de sources biologiques différentes. Elle s'inscrit dans un projet de soutenance mêlant biologie, bio-informatique, base de données et intelligence artificielle."),
    ("p", "Le laboratoire fournit des profils génétiques déjà produits. La plateforme ne prélève pas de cellules, ne séquence pas d'ADN et ne remplace pas l'analyse biologique : elle reçoit des données structurées, les valide, calcule un rapport de vraisemblance et produit un rapport lisible et prudent."),
    ("h2", "1.1 Problématique"),
    ("p", "Comment comparer deux profils STR de manière reproductible, explicable et scientifiquement honnête, tout en signalant clairement les cas où la conclusion est impossible (données insuffisantes, mélange, dégradation) ?"),
    ("h2", "1.2 Objet du document"),
    ("p", "Ce cahier des charges définit le périmètre, les acteurs, les exigences fonctionnelles et non fonctionnelles, l'architecture, le modèle de données, la méthode scientifique, le plan de tests, le planning et les risques du projet. Il sert de référence contractuelle entre l'équipe projet et le jury."),

    ("h1", "2. Objectifs"),
    ("h2", "2.1 Objectif général"),
    ("p", "Concevoir et livrer une application web fonctionnelle qui compare deux profils STR, calcule un rapport de vraisemblance, détecte les anomalies et produit un rapport PDF traçable."),
    ("h2", "2.2 Objectifs spécifiques"),
    ("bullets", [
        "Structurer les connaissances scientifiques (cellule, ADN, chromosomes, marqueurs STR, profil).",
        "Modéliser et implémenter une base MySQL réelle et normalisée.",
        "Implémenter le rapport de vraisemblance avec correction de sous-structure (Balding-Nichols, theta = 0,01).",
        "Gérer les cas dégradés : allèles manquants, échecs, mélanges, microvariants.",
        "Développer un module IA expérimental et l'évaluer honnêtement face à un classifieur à règles.",
        "Produire une application web avec authentification, pages liées, historique et export PDF.",
        "Documenter les limites scientifiques et l'usage responsable des données.",
    ]),

    ("h1", "3. Périmètre"),
    ("h2", "3.1 Inclus"),
    ("bullets", [
        "Saisie et import de profils STR sur 20 loci CODIS.",
        "Validation des allèles (format, plage, microvariants).",
        "Comparaison de deux profils et calcul du LR par locus.",
        "Classement du verdict et détection d'anomalies.",
        "Module IA de classification (forêt aléatoire) à titre expérimental.",
        "Comptes utilisateurs, sessions, rôles, journal d'audit.",
        "Base MySQL, scripts d'initialisation et jeu de démonstration.",
        "Rapport PDF et API JSON documentée.",
    ]),
    ("h2", "3.2 Exclus"),
    ("bullets", [
        "Prélèvement, extraction, amplification et séquençage de l'ADN.",
        "Déconvolution complète des mélanges et analyse de stutter.",
        "Calcul d'indice de paternité (PI) dédié aux liens de parenté.",
        "Interconnexion à des bases nationales ou internationales de profils.",
        "Validation réglementaire ISO/IEC 17025 et usage judiciaire.",
    ]),
    ("h2", "3.3 Hypothèses"),
    ("bullets", [
        "Les profils comparés portent sur les mêmes loci.",
        "Les allèles sont codés en texte (ex. 13/15, 14/14, 13/-, -).",
        "Les données sont synthétiques ou publiques, jamais des données personnelles réelles.",
        "La population de référence est choisie par l'utilisateur.",
    ]),

    ("h1", "4. Acteurs et cas d'usage"),
    ("table", ["Acteur", "Rôle", "Droits"], [
        ["Visiteur", "Découvre la plateforme", "Consulter la page publique, créer un compte"],
        ["Utilisateur", "Réalise les analyses", "Gérer ses profils et analyses, exporter les rapports"],
        ["Administrateur", "Supervise le système", "Compte de démonstration avec accès complet"],
        ["Laboratoire", "Fournit les profils", "Source externe des données, hors plateforme"],
        ["Jury", "Évalue le projet", "Consulter le code, les documents et la démonstration"],
    ]),
    ("h2", "4.1 Cas d'usage principaux"),
    ("table", ["ID", "Cas d'usage", "Acteur"], [
        ["UC01", "Créer un compte et se connecter", "Visiteur"],
        ["UC02", "Saisir un profil STR de 20 loci", "Utilisateur"],
        ["UC03", "Consulter la qualité d'un profil", "Utilisateur"],
        ["UC04", "Comparer deux profils", "Utilisateur"],
        ["UC05", "Lire le verdict et le détail par locus", "Utilisateur"],
        ["UC06", "Consulter les anomalies détectées", "Utilisateur"],
        ["UC07", "Exporter le rapport PDF", "Utilisateur"],
        ["UC08", "Consulter l'historique des analyses", "Utilisateur"],
        ["UC09", "Interroger l'API JSON", "Utilisateur / intégrateur"],
    ]),

    ("h1", "5. Exigences fonctionnelles"),
    ("table", ["ID", "Exigence", "Description", "Priorité"], [
        ["EF01", "Authentification", "Inscription, connexion, déconnexion, mot de passe haché (scrypt).", "Haute"],
        ["EF02", "Gestion des profils", "Créer, consulter, rechercher et supprimer un profil STR.", "Haute"],
        ["EF03", "Saisie des 20 loci", "Formulaire par locus avec validation du format.", "Haute"],
        ["EF04", "Validation des données", "Rejet des allèles hors plage et des profils vides.", "Haute"],
        ["EF05", "Comparaison", "Comparer deux profils et calculer le statut par locus.", "Haute"],
        ["EF06", "Rapport de vraisemblance", "Calcul du log10(LR) avec correction theta.", "Haute"],
        ["EF07", "Verdict", "Classer le résultat et permettre le refus de conclure.", "Haute"],
        ["EF08", "Module IA", "Afficher une classe prédite et sa confiance (expérimental).", "Moyenne"],
        ["EF09", "Rapport PDF", "Exporter un rapport complet et daté.", "Haute"],
        ["EF10", "Historique", "Lister les analyses et leurs résultats.", "Moyenne"],
        ["EF11", "Tableau de bord", "Afficher les indicateurs et la répartition des verdicts.", "Moyenne"],
        ["EF12", "API JSON", "Exposer les loci, populations, métriques et l'analyse.", "Moyenne"],
        ["EF13", "Journal d'audit", "Tracer connexions, créations, suppressions et analyses.", "Moyenne"],
    ]),

    ("h1", "6. Exigences non fonctionnelles"),
    ("table", ["ID", "Catégorie", "Exigence", "Critère"], [
        ["RNF01", "Performance", "Analyse de deux profils", "Moins de 2 secondes sur 20 loci"],
        ["RNF02", "Sécurité", "Mots de passe", "Hachage scrypt avec sel, jamais en clair"],
        ["RNF03", "Sécurité", "Formulaires", "Jeton CSRF sur toutes les écritures"],
        ["RNF04", "Sécurité", "Sessions", "Cookie signé, SameSite=Lax, expiration 14 jours"],
        ["RNF05", "Traçabilité", "Audit", "Journal des actions sensibles"],
        ["RNF06", "Ergonomie", "Interface", "Pages liées, responsive, messages clairs"],
        ["RNF07", "Portabilité", "Déploiement", "macOS, Linux, Docker, Render/Railway"],
        ["RNF08", "Maintenabilité", "Code", "Modules séparés, typage, tests automatisés"],
        ["RNF09", "Robustesse", "Données invalides", "Validation et messages d'erreur explicites"],
        ["RNF10", "Sauvegarde", "Base de données", "Script d'initialisation et export SQL"],
        ["RNF11", "Accessibilité", "Lecture", "Contrastes élevés, libellés explicites"],
        ["RNF12", "Reproductibilité", "Résultats", "Graines fixées, dépendances épinglées"],
    ]),

    ("h1", "7. Contraintes"),
    ("h2", "7.1 Contraintes techniques"),
    ("bullets", [
        "Environnement de développement : MacBook, VS Code, Python 3.13.",
        "Base de données relationnelle MySQL 8+.",
        "Application web FastAPI avec rendu serveur Jinja2.",
        "Versionnement Git et installation reproductible via requirements.txt.",
    ]),
    ("h2", "7.2 Contraintes légales et RGPD"),
    ("bullets", [
        "Aucune donnée personnelle réelle : profils synthétiques et fréquences publiques.",
        "Minimisation : seuls les codes anonymes et les allèles sont stockés.",
        "Information des utilisateurs sur les limites et l'usage pédagogique.",
        "Pas de transfert de données vers des bases nationales ou des tiers.",
        "Suppression possible des profils non utilisés par une analyse.",
    ]),
    ("h2", "7.3 Contraintes scientifiques"),
    ("bullets", [
        "Le LR dépend de la population de référence et de la qualité des profils.",
        "Une divergence doit contribuer négativement au LR (modèle de mutation).",
        "Le système doit pouvoir refuser de conclure.",
        "Les performances du module IA doivent être présentées sans circularité.",
    ]),

    ("h1", "8. Architecture technique"),
    ("h2", "8.1 Architecture logique"),
    ("p", "L'application suit une architecture en trois couches : présentation (Jinja2/Bootstrap), métier (services d'analyse, de sécurité et de rapports) et données (MySQL via SQLAlchemy). Le coeur scientifique est isolé dans le package cellid, réutilisable indépendamment du web."),
    ("h2", "8.2 Composants"),
    ("table", ["Composant", "Rôle"], [
        ["app/main.py", "Routes HTTP, pages, API, orchestration"],
        ["app/models.py", "11 tables SQLAlchemy et relations"],
        ["app/security.py", "Hachage scrypt, sessions, CSRF, dépendances"],
        ["app/services/analysis_service.py", "Comparaison, persistance, prédiction IA"],
        ["app/services/frequencies.py", "Chargement des fréquences réelles"],
        ["app/services/reports.py", "Génération du PDF ReportLab"],
        ["app/services/seed.py", "Fréquences Europe/Norvège et profils de démo"],
        ["cellid/analysis.py", "LR, Balding-Nichols, statuts, verdicts"],
        ["cellid/simulate.py", "Simulateurs A et B"],
        ["cellid/features.py", "13 variables du module IA"],
    ]),
    ("h2", "8.3 Flux d'une analyse"),
    ("p", "Utilisateur -> formulaire de sélection -> service d'analyse -> chargement des fréquences -> comparaison locus par locus -> calcul du LR et du verdict -> prédiction IA -> persistance MySQL -> page de résultat -> export PDF."),

    ("h1", "9. Modèle de données"),
    ("h2", "9.1 Entités et relations"),
    ("p", "Un individu possède un ou plusieurs échantillons. Un échantillon possède un ou plusieurs profils. Un profil contient un génotype par locus. Les fréquences alléliques sont rattachées à un locus et à une population. Une analyse relie deux profils, un utilisateur, des résultats par locus et des anomalies."),
    ("h2", "9.2 Tables"),
    ("table", ["Table", "Rôle"], [
        ["utilisateur", "Comptes, rôles, empreinte du mot de passe"],
        ["individu", "Code anonyme et origine des données"],
        ["echantillon", "Type de tissu et date de collecte"],
        ["profil", "Nom, qualité de lecture, auteur de l'import"],
        ["locus", "Nom, chromosome, plage allélique"],
        ["frequence_allelique", "Fréquence par locus, allèle et population"],
        ["genotype", "Allèles observés et statut par locus"],
        ["analyse", "Verdict, LR, posteriori, classe IA"],
        ["resultat_locus", "Statut et contribution LR par locus"],
        ["anomalie", "Perte d'allèle, mélange, divergence, parenté"],
        ["journal_audit", "Traçabilité des actions sensibles"],
    ]),
    ("h2", "9.3 Règles de gestion"),
    ("bullets", [
        "RG1 : un génotype est unique par couple (profil, locus).",
        "RG2 : une fréquence est unique par couple (locus, allèle, population).",
        "RG3 : un profil utilisé par une analyse ne peut pas être supprimé.",
        "RG4 : une analyse référence exactement deux profils.",
        "RG5 : les allèles sont stockés au dixième près pour gérer les microvariants.",
        "RG6 : le code anonyme d'un individu est unique.",
    ]),

    ("h1", "10. Méthode scientifique"),
    ("h2", "10.1 Données"),
    ("p", "Les fréquences alléliques proviennent du package scientifique norSTR (CRAN) : EuropaDB 2023 pour l'Europe et NorskDB 2023 pour la Norvège. Elles couvrent les 20 loci CODIS et incluent les microvariants (9.3, 14.3, 30.2, etc.). Les profils de démonstration sont générés à partir de ces fréquences, avec une graine fixée."),
    ("h2", "10.2 Rapport de vraisemblance"),
    ("p", "Pour un locus, le rapport de vraisemblance compare la probabilité des données sous l'hypothèse Hp (même personne) et sous Hd (personnes différentes). Pour une hétérozygote de fréquences p et q : numerateur = 2 x (theta + (1-theta)p) x (theta + (1-theta)q) ; denominateur = (1+theta)(1+2theta). Pour une homozygote de fréquence p : numerateur = (2theta + (1-theta)p) x (3theta + (1-theta)p) ; meme denominateur. Le LR total est le produit des LR par locus ; on affiche log10(LR)."),
    ("h2", "10.3 Divergences et mutations"),
    ("p", "Une divergence n'est pas neutre : sous Hp, elle exige une mutation (taux mu = 0,002 par allèle non partagé). Sa contribution vaut mu^k / P(genotype B), souvent négative. Sans ce terme, une exclusion pouvait afficher un LR positif, ce qui serait scientifiquement faux."),
    ("h2", "10.4 Statuts et verdicts"),
    ("table", ["Statut / verdict", "Signification"], [
        ["concordant", "Les deux génotypes sont identiques"],
        ["compatible", "Locus partiel compatible (allèle manquant)"],
        ["divergent", "Les génotypes sont incompatibles"],
        ["mixte", "Plus de deux allèles : mélange ou contamination"],
        ["sans donnee", "Locus illisible ou échec"],
        ["Concordance forte", "Aucune divergence et LR élevé"],
        ["Concordance probable", "Aucune divergence mais pouvoir limité"],
        ["Une divergence", "Une seule incohérence : mutation ou erreur technique"],
        ["Lien de parenté", "Compatibilité parent-enfant"],
        ["Exclusion", "Profils non concordants"],
        ["Mélange", "Contamination ou mélange détecté"],
        ["Données insuffisantes", "Moins de 8 loci exploitables"],
    ]),
    ("h2", "10.5 Limites"),
    ("bullets", [
        "Pas de déconvolution des mélanges ni de modélisation de la stutter.",
        "Le LR dépend fortement de la population de référence.",
        "Le posteriori affiché suppose un prior de 50/50.",
        "Le LR d'identité n'est pas applicable à un lien de parenté.",
        "Les données restent synthétiques : aucune validation judiciaire.",
    ]),

    ("h1", "11. Module d'intelligence artificielle"),
    ("h2", "11.1 Objectif"),
    ("p", "Le module IA ne remplace pas le LR. Il sert d'indicateur d'incertitude : à partir de 13 variables dérivées de l'analyse (nombre de loci, divergences, partiels, mélanges, taux, log10 LR par locus, partage d'allèles, z-score, ratio de compatibilité), il prédit une classe parmi six : même personne, dégradé, mutation, différent, parent-enfant, contaminé."),
    ("h2", "11.2 Protocole d'évaluation"),
    ("bullets", [
        "Validation croisée stratifiée à 5 plis sur la population d'entraînement.",
        "Test interne sur le simulateur A.",
        "Test externe sur le simulateur B et sur une autre population (Norvège).",
        "Comparaison systématique avec un classifieur à règles.",
        "Aucune optimisation sur le jeu de test externe.",
    ]),
    ("h2", "11.3 Résultats"),
    ("table", ["Approche", "Test interne Europe", "Test externe Norvège"], [
        ["Règles", "89,9 %", "90,6 %"],
        ["Régression logistique", "99,7 %", "89,7 %"],
        ["Forêt aléatoire", "99,9 %", "90,1 %"],
    ]),
    ("h2", "11.4 Conclusion honnête"),
    ("p", "Sur des fréquences réelles, l'IA n'apporte pas de gain significatif par rapport aux règles. Le score interne de 99,9 % est circulaire (même simulateur) et ne doit pas être présenté comme une performance. L'IA est donc conservée comme indicateur expérimental, clairement étiqueté dans l'interface, et le verdict principal reste fondé sur le LR et les règles."),

    ("h1", "12. Sécurité et protection des données"),
    ("bullets", [
        "Mots de passe hachés avec scrypt (sel aléatoire, 32 octets).",
        "Jeton CSRF sur chaque formulaire d'écriture.",
        "Cookie de session signé, SameSite=Lax, durée 14 jours.",
        "Contrôle d'accès : pages protégées par dépendance d'authentification.",
        "Journal d'audit : connexion, déconnexion, création/suppression, analyse.",
        "Données synthétiques : aucun nom réel, uniquement des codes anonymes.",
        "Suppression d'un profil bloquée s'il est utilisé par une analyse (intégrité).",
        "Aucune clé secrète en dur en production : variable d'environnement SECRET_KEY.",
    ]),

    ("h1", "13. Plan de tests"),
    ("table", ["Type", "Objectif", "Outils", "Nombre"], [
        ["Unitaire", "LR hétérozygote et homozygote, parse, verdicts", "pytest", "8"],
        ["Intégration", "Santé, pages, login, profils, analyses, PDF, API", "pytest + TestClient", "9"],
        ["API", "Loci, analyse identique, analyse différente", "httpx", "3"],
        ["Manuel", "Parcours utilisateur complet et rendu visuel", "Navigateur", "-"],
    ]),
    ("p", "Commande : pytest -q tests. Les tests web utilisent une base SQLite isolée et ne touchent jamais la base MySQL de démonstration."),

    ("h1", "14. Planning"),
    ("table", ["Phase", "Contenu", "Durée", "Livrable"], [
        ["1", "Compréhension scientifique et cadrage", "1 semaine", "Note de cadrage"],
        ["2", "État de l'art et bibliographie", "1 semaine", "Synthèse sourcée"],
        ["3", "Cahier des charges", "1 semaine", "Ce document"],
        ["4", "Analyse et conception UML", "1 semaine", "Diagrammes"],
        ["5", "Préparation des données", "1 semaine", "Fréquences nettoyées"],
        ["6", "Programmation bio-informatique", "2 semaines", "Package cellid"],
        ["7", "Module IA", "1 semaine", "Modèle + métriques"],
        ["8", "Base MySQL", "1 semaine", "Schéma + seed"],
        ["9", "Application web", "2 semaines", "Application fonctionnelle"],
        ["10", "Tests, mémoire, soutenance", "1 semaine", "Rapport + slides"],
    ]),

    ("h1", "15. Livrables"),
    ("bullets", [
        "Cahier des charges DOCX et PDF.",
        "Code source de l'application et du coeur scientifique.",
        "Schéma MySQL et script d'initialisation.",
        "Jeu de données de démonstration (7 profils).",
        "Modèle IA et métriques d'évaluation.",
        "Rapport PDF généré par l'application.",
        "Tests automatisés et documentation de déploiement.",
        "Support de soutenance et démonstration.",
    ]),

    ("h1", "16. Risques"),
    ("table", ["Risque", "Probabilité / Impact", "Parade"], [
        ["Données réelles indisponibles", "Élevée / Moyen", "Fréquences publiques + profils synthétiques"],
        ["Surpromesse de l'IA", "Moyenne / Élevé", "Tests externes, comparaison aux règles, étiquetage"],
        ["Fréquences inadaptées à la population", "Moyenne / Élevé", "Choix de population, mention des limites"],
        ["Faille d'authentification", "Faible / Élevé", "scrypt, CSRF, sessions signées, revue"],
        ["Perte de données", "Faible / Moyen", "Script d'initialisation, export SQL, Git"],
        ["Temps de développement", "Moyenne / Moyen", "Périmètre priorisé, itérations"],
        ["Mélange non déconvolué", "Élevée / Moyen", "Verdict dédié et refus de conclure"],
    ]),

    ("h1", "17. Limites et éthique"),
    ("p", "Le projet assume ses limites : données synthétiques, pas de validation par un laboratoire accrédité, pas d'usage judiciaire. L'objectif est pédagogique et méthodologique. L'interface affiche systématiquement les limites scientifiques et le système peut refuser de conclure. Aucune donnée personnelle réelle n'est collectée."),

    ("h1", "18. Conclusion"),
    ("p", "CELL-ID AI démontre une chaîne complète, de la notion biologique au rapport PDF, en passant par une base MySQL, un calcul de vraisemblance et un module IA évalué sans complaisance. Le projet est fonctionnel, testé, documenté et déployable. Sa principale qualité est l'honnêteté scientifique : il montre ce qu'il sait faire, mais aussi ce qu'il ne peut pas conclure."),

    ("h1", "Annexe A - Glossaire"),
    ("table", ["Terme", "Définition"], [
        ["ADN", "Acide désoxyribonucléique, support de l'information génétique"],
        ["STR", "Short Tandem Repeat, répétition courte de l'ADN"],
        ["Locus", "Position précise d'un marqueur sur un chromosome"],
        ["Allèle", "Version d'un marqueur à un locus donné"],
        ["Génotype", "Combinaison des allèles observés"],
        ["LR", "Rapport de vraisemblance entre deux hypothèses"],
        ["CODIS", "Ensemble de loci de référence utilisé aux États-Unis"],
        ["Balding-Nichols", "Modèle de correction de sous-structure des populations"],
        ["Microvariant", "Allèle de longueur non entière (ex. 9.3, 14.3)"],
    ]),
    ("h1", "Annexe B - Références"),
    ("bullets", [
        "Vigeland, M. D. (2023). norSTR: Allele frequencies for 50 forensic STR markers. CRAN.",
        "Balding, D. J., Nichols, R. A. (1994). DNA profile match probability calculation. Heredity.",
        "NIST STRBase. https://strbase.nist.gov/",
        "ENFSI. Recommandations sur l'interprétation des preuves ADN.",
        "ISFG. Recommandations sur l'interprétation des mélanges et des parentés.",
        "Butler, J. M. (2015). Advanced Topics in Forensic DNA Typing. Elsevier.",
    ]),
    ("h1", "Annexe C - Démonstration"),
    ("table", ["Élément", "Valeur"], [
        ["URL locale", "http://127.0.0.1:8000"],
        ["Documentation API", "http://127.0.0.1:8000/docs"],
        ["Compte de démonstration", "demo@cellid.ai"],
        ["Mot de passe", "demo1234"],
        ["Profils fournis", "7 (même personne, différent, parent-enfant, dégradé, contaminé, mutation)"],
    ]),

    ("h1", "Annexe D - Diagrammes UML"),
    ("p", "Les diagrammes ci-dessous sont générés par le script scripts/generate_uml.py (Graphviz et matplotlib). Les sources .dot et les versions SVG sont fournies dans docs/uml/."),
    ("h2", "D.1 Cas d'utilisation"),
    ("image", "docs/uml/cas_utilisation.png", 16.5),
    ("p", "Figure D.1 - Acteurs et cas d'utilisation de la plateforme."),
    ("h2", "D.2 Diagramme de classes"),
    ("image", "docs/uml/classes.png", 16.5),
    ("p", "Figure D.2 - Classes métier, attributs principaux et cardinalités."),
    ("h2", "D.3 Diagramme de séquence"),
    ("image", "docs/uml/sequence.png", 16.5),
    ("p", "Figure D.3 - Comparaison de deux profils, du formulaire au rapport PDF."),
    ("h2", "D.4 Modèle logique de données"),
    ("image", "docs/uml/mld.png", 16.5),
    ("p", "Figure D.4 - Modèle logique de données MySQL (11 tables)."),
]


# ---------------------------------------------------------------------------
# Rendus
# ---------------------------------------------------------------------------
def _iter_blocks():
    for block in CONTENU:
        yield block


def render_docx(path: Path) -> None:
    from docx import Document
    from docx.enum.text import WD_ALIGN_PARAGRAPH
    from docx.shared import Cm, Pt, RGBColor
    from docx.oxml import OxmlElement
    from docx.oxml.ns import qn

    doc = Document()
    section = doc.sections[0]
    section.page_height = Cm(29.7)
    section.page_width = Cm(21.0)
    section.top_margin = Cm(2)
    section.bottom_margin = Cm(2)
    section.left_margin = Cm(2.2)
    section.right_margin = Cm(2.2)

    styles = doc.styles
    normal = styles["Normal"]
    normal.font.name = "Calibri"
    normal.font.size = Pt(10.5)
    normal.paragraph_format.space_after = Pt(6)
    normal.paragraph_format.line_spacing = 1.15

    for name, size, color in [("Heading 1", 16, RGBColor(0x0B, 0x1F, 0x1A)), ("Heading 2", 12.5, RGBColor(0x0F, 0x7B, 0x5F))]:
        st = styles[name]
        st.font.name = "Calibri"
        st.font.size = Pt(size)
        st.font.color.rgb = color
        st.paragraph_format.space_before = Pt(14)
        st.paragraph_format.space_after = Pt(6)

    # En-tête / pied de page
    header = section.header.paragraphs[0]
    header.text = "CELL-ID AI - Cahier des charges"
    header.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    for run in header.runs:
        run.font.size = Pt(8)
        run.font.color.rgb = RGBColor(0x6B, 0x7F, 0x79)

    footer = section.footer.paragraphs[0]
    footer.text = "Document pédagogique - Version 1.0"
    footer.alignment = WD_ALIGN_PARAGRAPH.CENTER
    for run in footer.runs:
        run.font.size = Pt(8)
        run.font.color.rgb = RGBColor(0x6B, 0x7F, 0x79)

    # Page de garde
    for _ in range(5):
        doc.add_paragraph()
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run("CELL-ID AI")
    r.bold = True
    r.font.size = Pt(34)
    r.font.color.rgb = RGBColor(0x0F, 0x7B, 0x5F)
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run(TITRE)
    r.bold = True
    r.font.size = Pt(26)
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run(SOUS_TITRE)
    r.font.size = Pt(13)
    r.font.color.rgb = RGBColor(0x6B, 0x7F, 0x79)
    for _ in range(6):
        doc.add_paragraph()
    meta = [("Version", VERSION), ("Date", DATE), ("Auteur", AUTEUR), ("Destinataire", DESTINATAIRE)]
    table = doc.add_table(rows=0, cols=2)
    table.style = "Table Grid"
    for k, v in meta:
        cells = table.add_row().cells
        cells[0].text = k
        cells[1].text = v
        cells[0].paragraphs[0].runs[0].bold = True
    doc.add_page_break()

    # Sommaire simple
    doc.add_heading("Sommaire", level=1)
    for kind, *rest in CONTENU:
        if kind == "h1":
            doc.add_paragraph(rest[0], style="List Bullet")
        elif kind == "h2":
            p = doc.add_paragraph("    " + rest[0], style="List Bullet")
            for run in p.runs:
                run.font.size = Pt(9.5)
    doc.add_page_break()

    for block in CONTENU:
        kind = block[0]
        if kind == "h1":
            doc.add_heading(block[1], level=1)
        elif kind == "h2":
            doc.add_heading(block[1], level=2)
        elif kind == "p":
            doc.add_paragraph(block[1])
        elif kind == "bullets":
            for item in block[1]:
                doc.add_paragraph(item, style="List Bullet")
        elif kind == "table":
            headers, rows = block[1], block[2]
            table = doc.add_table(rows=1, cols=len(headers))
            table.style = "Light Grid Accent 1"
            hdr = table.rows[0].cells
            for i, h in enumerate(headers):
                hdr[i].text = h
                for run in hdr[i].paragraphs[0].runs:
                    run.bold = True
            for row in rows:
                cells = table.add_row().cells
                for i, value in enumerate(row):
                    cells[i].text = str(value)
            doc.add_paragraph()
        elif kind == "image":
            image_path, width_cm = block[1], block[2]
            doc.add_picture(str(ROOT / image_path), width=Cm(width_cm))
            doc.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER
        elif kind == "pagebreak":
            doc.add_page_break()

    doc.save(path)


def render_pdf(path: Path) -> None:
    import io

    from reportlab.lib import colors
    from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
    from reportlab.lib.units import cm
    from reportlab.platypus import PageBreak, Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

    GREEN = colors.HexColor("#0F7B5F")
    DARK = colors.HexColor("#0B1F1A")
    MUTED = colors.HexColor("#6B7F79")
    LIGHT = colors.HexColor("#EEF6F3")
    LINE = colors.HexColor("#DCE7E3")

    ss = getSampleStyleSheet()
    styles = {
        "cover_title": ParagraphStyle("cover_title", parent=ss["Title"], fontName="Helvetica-Bold", fontSize=34, textColor=GREEN, leading=40, spaceAfter=8),
        "cover_sub": ParagraphStyle("cover_sub", parent=ss["Normal"], fontName="Helvetica", fontSize=13, textColor=MUTED, alignment=TA_CENTER, leading=18),
        "cover_meta": ParagraphStyle("cover_meta", parent=ss["Normal"], fontName="Helvetica", fontSize=10, textColor=DARK),
        "h1": ParagraphStyle("H1", parent=ss["Heading1"], fontName="Helvetica-Bold", fontSize=16, textColor=DARK, spaceBefore=16, spaceAfter=7, leading=20),
        "h2": ParagraphStyle("H2", parent=ss["Heading2"], fontName="Helvetica-Bold", fontSize=12.5, textColor=GREEN, spaceBefore=11, spaceAfter=4, leading=16),
        "body": ParagraphStyle("body", parent=ss["Normal"], fontName="Helvetica", fontSize=9.6, leading=14, alignment=TA_JUSTIFY, textColor=colors.HexColor("#1B2622"), spaceAfter=5),
        "bullet": ParagraphStyle("bullet", parent=ss["Normal"], fontName="Helvetica", fontSize=9.4, leading=13.5, leftIndent=14, bulletIndent=4, spaceAfter=2, textColor=colors.HexColor("#1B2622")),
        "toc_title": ParagraphStyle("toc_title", parent=ss["Heading1"], fontName="Helvetica-Bold", fontSize=18, textColor=DARK, spaceAfter=10),
        "toc_item": ParagraphStyle("toc_item", parent=ss["Normal"], fontName="Helvetica", fontSize=9.6, leading=15, textColor=colors.HexColor("#1B2622")),
        "toc_page": ParagraphStyle("toc_page", parent=ss["Normal"], fontName="Helvetica-Bold", fontSize=9.6, leading=15, textColor=GREEN, alignment=2),
    }

    class RecordingDoc(SimpleDocTemplate):
        def __init__(self, *args, **kwargs):
            super().__init__(*args, **kwargs)
            self.recorded: list[tuple[str, int]] = []

        def afterFlowable(self, flowable):
            if isinstance(flowable, Paragraph) and flowable.style.name == "H1":
                self.recorded.append((flowable.getPlainText(), self.page))

    def footer(canvas, doc):
        if doc.page == 1:
            return
        canvas.saveState()
        canvas.setFont("Helvetica", 7.5)
        canvas.setFillColor(MUTED)
        canvas.drawString(2.2 * cm, 1.1 * cm, "CELL-ID AI - Cahier des charges")
        canvas.drawRightString(A4[0] - 2.2 * cm, 1.1 * cm, f"Page {doc.page}")
        canvas.setStrokeColor(LINE)
        canvas.line(2.2 * cm, 1.45 * cm, A4[0] - 2.2 * cm, 1.45 * cm)
        canvas.restoreState()

    all_h1 = [b[1] for b in CONTENU if b[0] == "h1"]
    available = A4[0] - 4.4 * cm

    def build_once(target, page_map):
        doc = RecordingDoc(
            target,
            pagesize=A4,
            leftMargin=2.2 * cm,
            rightMargin=2.2 * cm,
            topMargin=1.9 * cm,
            bottomMargin=1.9 * cm,
            title="Cahier des charges - CELL-ID AI",
            author=AUTEUR,
        )
        story = []
        story.append(Spacer(1, 5.5 * cm))
        story.append(Paragraph("CELL-ID AI", styles["cover_title"]))
        story.append(Paragraph(TITRE, ParagraphStyle("ct", parent=styles["cover_title"], fontSize=24, textColor=DARK)))
        story.append(Spacer(1, 0.4 * cm))
        story.append(Paragraph(SOUS_TITRE, styles["cover_sub"]))
        story.append(Spacer(1, 4.5 * cm))
        meta_rows = [[Paragraph(f"<b>{k}</b>", styles["cover_meta"]), Paragraph(v, styles["cover_meta"])] for k, v in [("Version", VERSION), ("Date", DATE), ("Auteur", AUTEUR), ("Destinataire", DESTINATAIRE)]]
        mt = Table(meta_rows, colWidths=[3.5 * cm, 8.5 * cm], hAlign="CENTER")
        mt.setStyle(TableStyle([("LINEBELOW", (0, 0), (-1, -2), 0.4, LINE), ("TOPPADDING", (0, 0), (-1, -1), 5), ("BOTTOMPADDING", (0, 0), (-1, -1), 5)]))
        story.append(mt)
        story.append(PageBreak())

        story.append(Paragraph("Sommaire", styles["toc_title"]))
        story.append(Spacer(1, 0.2 * cm))
        toc_rows = []
        for title in all_h1:
            page = str(page_map.get(title, "")) if page_map else ""
            toc_rows.append([Paragraph(title, styles["toc_item"]), Paragraph(page, styles["toc_page"])])
        toc = Table(toc_rows, colWidths=[available - 1.6 * cm, 1.6 * cm])
        toc.setStyle(TableStyle([
            ("LINEBELOW", (0, 0), (-1, -2), 0.3, LINE),
            ("VALIGN", (0, 0), (-1, -1), "BOTTOM"),
            ("TOPPADDING", (0, 0), (-1, -1), 4),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
            ("LEFTPADDING", (0, 0), (-1, -1), 0),
            ("RIGHTPADDING", (0, 0), (-1, -1), 0),
        ]))
        story.append(toc)
        story.append(PageBreak())

        for block in CONTENU:
            kind = block[0]
            if kind == "h1":
                story.append(Paragraph(block[1], styles["h1"]))
            elif kind == "h2":
                story.append(Paragraph(block[1], styles["h2"]))
            elif kind == "p":
                story.append(Paragraph(block[1], styles["body"]))
            elif kind == "bullets":
                for item in block[1]:
                    story.append(Paragraph(item, styles["bullet"], bulletText="\u2022"))
            elif kind == "table":
                headers, rows = block[1], block[2]
                data = [[Paragraph(f"<b>{h}</b>", ParagraphStyle("th", parent=styles["body"], fontSize=8, textColor=colors.white)) for h in headers]]
                for row in rows:
                    data.append([Paragraph(str(v), ParagraphStyle("td", parent=styles["body"], fontSize=7.8, leading=10.5, spaceAfter=0)) for v in row])
                ncol = len(headers)
                if ncol == 2:
                    widths = [available * 0.32, available * 0.68]
                elif ncol == 3:
                    widths = [available * 0.18, available * 0.52, available * 0.30]
                elif ncol == 4:
                    widths = [available * 0.08, available * 0.22, available * 0.55, available * 0.15]
                else:
                    widths = [available / ncol] * ncol
                table = Table(data, colWidths=widths, repeatRows=1)
                table.setStyle(TableStyle([
                    ("BACKGROUND", (0, 0), (-1, 0), DARK),
                    ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, LIGHT]),
                    ("GRID", (0, 0), (-1, -1), 0.3, LINE),
                    ("VALIGN", (0, 0), (-1, -1), "TOP"),
                    ("TOPPADDING", (0, 0), (-1, -1), 3),
                    ("BOTTOMPADDING", (0, 0), (-1, -1), 3),
                    ("LEFTPADDING", (0, 0), (-1, -1), 4),
                    ("RIGHTPADDING", (0, 0), (-1, -1), 4),
                ]))
                story.append(Spacer(1, 2))
                story.append(table)
                story.append(Spacer(1, 5))
            elif kind == "image":
                from reportlab.platypus import Image as RLImage

                image_path, width_cm = block[1], block[2]
                img = RLImage(str(ROOT / image_path))
                width = width_cm * cm
                height = width * img.drawHeight / img.drawWidth
                max_height = 20.5 * cm
                if height > max_height:
                    width = max_height * img.drawWidth / img.drawHeight
                    height = max_height
                img.drawWidth, img.drawHeight = width, height
                story.append(Spacer(1, 4))
                story.append(img)
                story.append(Spacer(1, 4))
            elif kind == "pagebreak":
                story.append(PageBreak())

        doc.build(story, onFirstPage=footer, onLaterPages=footer)
        return dict(doc.recorded)

    first_pass = build_once(io.BytesIO(), None)
    build_once(str(path), first_pass)



def main() -> None:
    docx_path = DOCS / "Cahier_des_charges_CELL-ID_AI.docx"
    pdf_path = DOCS / "Cahier_des_charges_CELL-ID_AI.pdf"
    render_docx(docx_path)
    render_pdf(pdf_path)
    print(f"DOCX : {docx_path} ({docx_path.stat().st_size / 1024:.0f} Ko)")
    print(f"PDF  : {pdf_path} ({pdf_path.stat().st_size / 1024:.0f} Ko)")


if __name__ == "__main__":
    main()
