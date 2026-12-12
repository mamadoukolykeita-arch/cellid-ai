"""Contenu structuré du mémoire de soutenance CELL-ID AI.

Les blocs sont rendus par scripts/generate_memoire.py (DOCX + PDF).
Types : ("h1"|"h2"|"p"|"bullets"|"table"|"figure"|"code"|"quote"|"pagebreak", ...)
"""
from __future__ import annotations

from cellid.loci import LOCI

# ---------------------------------------------------------------------------
# Métadonnées
# ---------------------------------------------------------------------------
TITRE = "CELL-ID AI"
SOUS_TITRE = "Plateforme de vérification de concordance génétique entre profils STR"
SOUS_SOUS_TITRE = (
    "Conception d'une application web couplant bio-informatique, base de données relationnelle "
    "et apprentissage automatique"
)
AUTEUR = "Mamadou Koly Keita"
ANNEE = "2026"
VERSION = "1.0 — Décembre 2026"
MENTION = "Mémoire de projet de fin d'études"
ENCADRANT = "Encadrant : Équipe pédagogique"
ETABLISSEMENT = "Établissement : Formation supérieure en bio-informatique"

# ---------------------------------------------------------------------------
# Table des 20 loci (générée depuis le référentiel du code)
# ---------------------------------------------------------------------------
LOCI_ROWS = [[nom, str(chrom), f"{lo} – {hi}"] for nom, chrom, lo, hi in LOCI]

# ---------------------------------------------------------------------------
# Contenu
# ---------------------------------------------------------------------------
CONTENU: list[tuple] = [
    # =====================================================================
    # Liminaires
    # =====================================================================
    ("h1", "Résumé"),
    ("p",
     "Ce mémoire présente CELL-ID AI, une plateforme web de vérification de concordance entre deux profils "
     "d'ADN STR. Le travail couvre l'ensemble de la chaîne : modélisation du domaine biologique, conception "
     "d'une base de données relationnelle, implémentation d'un rapport de vraisemblance (likelihood ratio, LR) "
     "avec correction de sous-structure de Balding-Nichols, gestion des échantillons dégradés et des mélanges, "
     "production d'un rapport PDF et évaluation d'un module d'apprentissage automatique."),
    ("p",
     "Les fréquences alléliques utilisées sont des données publiques réelles issues du package scientifique "
     "norSTR (EuropaDB 2023 et NorskDB 2023), couvrant les vingt loci CODIS et les microvariants. Les profils "
     "comparés sont synthétiques, générés à partir de ces fréquences : aucune donnée personnelle réelle n'est "
     "utilisée. L'application est développée avec FastAPI, MySQL, SQLAlchemy, Jinja2 et scikit-learn."),
    ("p",
     "Les résultats montrent que la plateforme retrouve correctement les scénarios attendus : concordance forte "
     "pour deux prélèvements d'une même personne (log10(LR) = 22,40), exclusion pour deux personnes différentes "
     "(log10(LR) = -26,88), compatibilité parent-enfant, perte d'allèle sur ADN dégradé et mélange détecté. "
     "Le module IA, évalué sur une population externe, atteint 90,1 %, sans dépasser le classifieur à règles "
     "(90,6 %) : ce résultat négatif est assumé et discuté. La contribution principale est moins la performance "
     "brute que l'honnêteté méthodologique : le système sait dire qu'il ne peut pas conclure."),
    ("p",
     "Mots-clés : ADN, STR, CODIS, rapport de vraisemblance, Balding-Nichols, bio-informatique, MySQL, FastAPI, "
     "apprentissage automatique, criminalistique."),

    ("h1", "Abstract"),
    ("p",
     "This report presents CELL-ID AI, a web platform for verifying the concordance between two STR DNA profiles. "
     "The work covers the full chain: biological domain modelling, relational database design, a likelihood ratio "
     "with Balding-Nichols sub-structure correction, handling of degraded samples and mixtures, PDF reporting and "
     "the evaluation of a machine-learning module."),
    ("p",
     "Allele frequencies are real public data from the norSTR scientific package (EuropaDB 2023 and NorskDB 2023), "
     "covering the twenty CODIS loci and microvariants. Compared profiles are synthetic and generated from these "
     "frequencies; no real personal data is used. The application is built with FastAPI, MySQL, SQLAlchemy, Jinja2 "
     "and scikit-learn. Expected scenarios are correctly recovered: strong support for two samples from the same "
     "person (log10(LR) = 22.40), exclusion for different persons (log10(LR) = -26.88), parent-child compatibility, "
     "allele drop-out on degraded DNA and detected contamination. Evaluated on an external population, the ML module "
     "reaches 90.1%, below the rule-based classifier (90.6%). This negative result is acknowledged and discussed. "
     "The main contribution is methodological honesty: the system can refuse to conclude."),
    ("p",
     "Keywords: DNA, STR, CODIS, likelihood ratio, Balding-Nichols, bioinformatics, MySQL, FastAPI, machine learning, "
     "forensic science."),

    ("h1", "Remerciements"),
    ("p",
     "Je remercie l'ensemble des enseignants qui ont accompagné ce projet, en particulier ceux qui ont insisté sur "
     "une idée simple et exigeante : un résultat scientifique n'a de valeur que si l'on sait expliquer comment il a "
     "été obtenu et ce qu'il ne permet pas de conclure."),
    ("p",
     "Je remercie également les mainteneurs des logiciels libres utilisés — Python, FastAPI, SQLAlchemy, scikit-learn, "
     "ReportLab, Graphviz — ainsi que Magnus Dehli Vigeland, auteur du package norSTR, dont les données publiques "
     "ont rendu ce travail possible sans recourir à des données personnelles."),
    ("p",
     "Enfin, je remercie les membres du jury pour le temps consacré à la lecture de ce mémoire et à l'évaluation de "
     "la démonstration."),

    ("h1", "Sommaire"),

    ("h1", "Liste des abréviations"),
    ("table", ["Sigle", "Signification"], [
        ["ADN", "Acide désoxyribonucléique"],
        ["STR", "Short Tandem Repeat — répétition courte en tandem"],
        ["CODIS", "Combined DNA Index System"],
        ["LR", "Likelihood Ratio — rapport de vraisemblance"],
        ["IBS", "Identity By State — partage d'allèles identiques par état"],
        ["PCR", "Polymerase Chain Reaction — réaction de polymérisation en chaîne"],
        ["RFU", "Relative Fluorescence Units — unités relatives de fluorescence"],
        ["IA", "Intelligence artificielle"],
        ["RGPD", "Règlement général sur la protection des données"],
        ["CSRF", "Cross-Site Request Forgery"],
        ["API", "Application Programming Interface"],
        ["MLD", "Modèle logique de données"],
    ], "Abréviations utilisées dans le mémoire."),

    # =====================================================================
    # Introduction
    # =====================================================================
    ("h1", "Introduction générale"),
    ("p",
     "L'identification génétique est devenue, en quelques décennies, l'un des outils les plus puissants de "
     "l'investigation scientifique. À partir d'une trace biologique — salive, sang, cheveu, cellule de peau — les "
     "laboratoires extraient l'ADN, amplifient des marqueurs répétés et produisent un profil numérique. Comparer deux "
     "profils revient alors à se demander : ces deux traces peuvent-elles provenir de la même personne, ou de deux "
     "personnes différentes ?"),
    ("p",
     "La réponse n'est jamais un simple « oui » ou « non ». Elle est probabiliste, conditionnée par la population de "
     "référence, par la qualité des échantillons et par les hypothèses formulées. Un profil dégradé perd des allèles ; "
     "un mélange contient plusieurs contributeurs ; une mutation peut faire diverger un locus. Un outil sérieux doit "
     "donc non seulement calculer, mais aussi expliquer, nuancer et parfois refuser de conclure."),
    ("p",
     "C'est cette exigence qui structure le projet CELL-ID AI. L'objectif n'était pas de reproduire un logiciel "
     "judiciaire complet, ni de rivaliser avec les suites commerciales utilisées par les laboratoires accrédités. "
     "L'objectif était de construire, de bout en bout, une application réelle et vérifiable : un domaine biologique "
     "correctement modélisé, une base de données relationnelle, un calcul de rapport de vraisemblance transparent, "
     "une interface web utilisable, un rapport exportable et un module d'apprentissage automatique évalué sans "
     "complaisance."),
    ("p",
     "Le projet s'inscrit dans un cadre pédagogique. Les données personnelles réelles sont interdites, les profils "
     "utilisés sont synthétiques, et les fréquences alléliques proviennent de tables publiques. Cette contrainte "
     "n'affaiblit pas la démarche : elle la rend reproductible et diffusable. Elle impose en revanche de distinguer "
     "clairement ce qui relève de la démonstration technique de ce qui relèverait d'une expertise judiciaire."),
    ("h2", "Problématique"),
    ("p",
     "Comment comparer deux profils STR de manière reproductible, explicable et scientifiquement honnête, tout en "
     "signalant explicitement les cas où la conclusion est impossible — données insuffisantes, mélange, dégradation, "
     "lien de parenté ?"),
    ("h2", "Objectifs du travail"),
    ("bullets", [
        "Structurer les connaissances biologiques nécessaires : cellule, ADN, chromosomes, marqueurs STR, profil.",
        "Concevoir et implémenter une base de données MySQL normalisée, avec contraintes et journal d'audit.",
        "Calculer un rapport de vraisemblance par locus, avec correction de sous-structure et modèle de mutation.",
        "Gérer les cas dégradés : allèles manquants, échecs, microvariants, mélanges.",
        "Développer une application web complète : authentification, profils, analyses, historique, export PDF.",
        "Évaluer un module IA sur des données simulées et sur une population externe, en le comparant aux règles.",
        "Documenter les limites scientifiques, éthiques et réglementaires de l'outil.",
    ]),
    ("h2", "Organisation du mémoire"),
    ("p",
     "Le chapitre 1 présente le contexte biologique et la problématique. Le chapitre 2 dresse l'état de l'art de "
     "l'interprétation statistique et des outils existants. Le chapitre 3 formalise les besoins. Le chapitre 4 décrit "
     "la conception logicielle et les diagrammes UML. Le chapitre 5 détaille la méthodologie scientifique. Le "
     "chapitre 6 présente l'implémentation. Le chapitre 7 évalue les résultats obtenus. Le chapitre 8 discute les "
     "limites et les perspectives. La conclusion générale synthétise les apports du projet."),

    # =====================================================================
    # Chapitre 1
    # =====================================================================
    ("h1", "Chapitre 1 — Contexte biologique et problématique"),
    ("h2", "1.1 La cellule, l'ADN et le génome"),
    ("p",
     "La cellule est l'unité de base du vivant. Chez les eucaryotes, son noyau contient l'information génétique sous "
     "forme d'ADN, une molécule composée de deux brins complémentaires et enroulée en chromosomes. L'ADN est formé "
     "d'une succession de nucléotides — adénine, thymine, guanine, cytosine — dont l'ordre constitue le code génétique. "
     "Le génome humain compte environ trois milliards de paires de bases et vingt mille gènes codants."),
    ("p",
     "Une infime partie de cet ensemble varie d'un individu à l'autre. Pourtant, ce sont précisément ces variations "
     "qui permettent l'identification. Deux personnes non apparentées partagent environ 99,9 % de leur séquence ; "
     "l'identification génétique exploite le 0,1 % restant, en particulier des zones non codantes très polymorphes."),
    ("h2", "1.2 Les marqueurs STR"),
    ("p",
     "Les STR (Short Tandem Repeats) sont des répétitions en tandem de deux à sept paires de bases. Le nombre de "
     "répétitions varie d'un individu à l'autre, ce qui produit des allèles de longueurs différentes. Un individu "
     "possède deux allèles par locus, hérités de ses deux parents : le génotype est donc codé par le couple "
     "d'allèles observés, par exemple 13/15."),
    ("p",
     "Plusieurs propriétés rendent les STR particulièrement adaptés à l'identification : ils sont abondants dans le "
     "génome, très polymorphes, transmis selon les lois de Mendel et analysables par PCR multiplex à partir de faibles "
     "quantités d'ADN. Les principaux inconvénients sont la présence de stutter (produits d'amplification décalés "
     "d'une répétition), les microvariants (allèles de longueur non entière, comme 9.3 ou 14.3) et la sensibilité "
     "à la dégradation."),
    ("h2", "1.3 Le système CODIS et les vingt loci"),
    ("p",
     "Le système CODIS (Combined DNA Index System) a été développé aux États-Unis pour l'échange de profils entre "
     "laboratoires. Historiquement fondé sur treize loci, il repose depuis 2017 sur un noyau de vingt loci, ce qui "
     "augmente fortement le pouvoir discriminant et la robustesse inter-laboratoires. Les kits commerciaux "
     "(GlobalFiler, PowerPlex Fusion, VeriFiler, etc.) amplifient ces loci avec des marqueurs supplémentaires."),
    ("table", ["Locus", "Chromosome", "Plage allélique (pb)"], LOCI_ROWS,
     "Les vingt loci CODIS utilisés par CELL-ID AI."),
    ("p",
     "La plateforme stocke, pour chaque locus, son chromosome et sa plage allélique. Ces bornes servent à valider les "
     "saisies et à détecter les valeurs aberrantes. Les microvariants sont acceptés et stockés au dixième près."),
    ("h2", "1.4 Du prélèvement au profil numérique"),
    ("p",
     "La chaîne analytique comporte plusieurs étapes. Le prélèvement est d'abord conditionné et tracé. L'ADN est "
     "extrait, puis quantifié. Une PCR multiplex amplifie simultanément les vingt loci. Les produits sont séparés par "
     "électrophorèse capillaire, et un logiciel de lecture convertit les signaux de fluorescence en pics, mesurés en "
     "RFU (unités relatives de fluorescence). Enfin, un seuil analytique permet d'appeler les allèles."),
    ("p",
     "Plusieurs phénomènes compliquent cette lecture : la dégradation fragmente l'ADN et fait chuter les grands "
     "allèles ; la présence de plusieurs contributeurs crée des pics supplémentaires ; le stutter ajoute des pics "
     "secondaires ; des allèles parasites (drop-in) peuvent apparaître à faible hauteur. Un profil n'est donc jamais "
     "une vérité brute : c'est le résultat d'une interprétation technique."),
    ("h2", "1.5 Problématique scientifique"),
    ("p",
     "Comparer deux profils soulève trois difficultés. La première est statistique : quelle est la probabilité "
     "d'observer une concordance si les deux profils proviennent de personnes différentes ? Cette probabilité dépend "
     "des fréquences alléliques de la population de référence. La deuxième est génétique des populations : les "
     "fréquences varient entre groupes, et une correction de sous-structure est nécessaire pour éviter de surestimer "
     "le poids de la preuve. La troisième est analytique : que faire lorsqu'un locus manque, qu'un mélange est "
     "présent, ou qu'une seule divergence subsiste ?"),
    ("p",
     "La littérature forensique répond à ces questions par le rapport de vraisemblance (LR). Ce projet adopte cette "
     "approche, mais l'inscrit dans un cadre explicite : chaque locus est affiché, chaque contribution est calculée, "
     "et le verdict final peut être « données insuffisantes »."),
    ("h2", "1.6 Objectifs et contribution"),
    ("p",
     "La contribution du projet est triple. Sur le plan logiciel, il fournit une application web complète et "
     "déployable, avec base de données, authentification, API et rapports. Sur le plan scientifique, il implémente "
     "un LR transparent, corrigé pour la sous-structure et enrichi d'un terme de mutation. Sur le plan "
     "méthodologique, il évalue un module IA sur une population externe et montre qu'un score interne élevé peut "
     "être trompeur."),

    # =====================================================================
    # Chapitre 2
    # =====================================================================
    ("h1", "Chapitre 2 — État de l'art"),
    ("h2", "2.1 L'interprétation statistique de la preuve"),
    ("p",
     "L'interprétation de l'ADN repose sur un principe formulé par Evett et Weir : la preuve ne se résume pas à une "
     "probabilité que le suspect soit la source, mais à un rapport de probabilités entre deux hypothèses concurrentes. "
     "On note Hp l'hypothèse de la poursuite (les deux profils proviennent de la même personne) et Hd l'hypothèse de "
     "la défense (ils proviennent de deux personnes différentes). Le rapport de vraisemblance est le rapport des "
     "probabilités des données sous chacune des hypothèses."),
    ("quote",
     "LR = P(données | Hp) / P(données | Hd)"),
    ("p",
     "Un LR supérieur à 1 soutient Hp ; un LR inférieur à 1 soutient Hd. Le logarithme décimal permet de manipuler "
     "des ordres de grandeur très variables. Le LR ne dit rien, à lui seul, sur la probabilité a posteriori : celle-ci "
     "dépend d'un prior, que le laboratoire ne connaît généralement pas. La plateforme affiche donc un posteriori "
     "uniquement à titre indicatif, en supposant un prior de 50/50."),
    ("p",
     "Les recommandations de l'ENFSI et de l'ISFG insistent sur la formulation des propositions, la transparence du "
     "calcul et l'usage d'une échelle verbale. Elles rappellent aussi qu'un LR n'a de sens que pour des propositions "
     "mutuellement exclusives et pertinentes dans le contexte de l'affaire."),
    ("h2", "2.2 La correction de sous-structure"),
    ("p",
     "Les fréquences alléliques sont estimées sur des échantillons de population. Deux individus d'une même "
     "sous-population peuvent être apparentés plus récemment que la moyenne, ce qui augmente la probabilité de "
     "partager des allèles rares. Ignorer ce phénomène conduit à surestimer le LR. Le modèle de Balding-Nichols "
     "introduit un paramètre theta, appelé coefficient de consanguinité ou de sous-structure, qui corrige les "
     "probabilités de génotype."),
    ("p",
     "Pour un hétérozygote de fréquences p et q, la probabilité de rencontre corrigée s'écrit :"),
    ("p",
     "P(AB) = 2 x (theta + (1 - theta) x p) x (theta + (1 - theta) x q) / ((1 + theta) x (1 + 2 x theta))."),
    ("p",
     "Pour un homozygote de fréquence p :"),
    ("p",
     "P(AA) = (2 x theta + (1 - theta) x p) x (3 x theta + (1 - theta) x p) / ((1 + theta) x (1 + 2 x theta))."),
    ("p",
     "La valeur theta = 0,01 est couramment utilisée comme hypothèse prudente pour des populations européennes. "
     "Elle n'est pas universelle : elle doit être adaptée à la population et au contexte."),
    ("h2", "2.3 Échantillons difficiles : dégradation, mélanges, stutter"),
    ("p",
     "Un ADN dégradé produit des allèles manquants, surtout pour les grands fragments. On parle de drop-out. À "
     "l'inverse, un allèle parasite peut apparaître (drop-in). Les mélanges combinent les profils de plusieurs "
     "contributeurs : les pics sont alors plus nombreux que deux par locus, et leur hauteur relative reflète la "
     "proportion de chaque contributeur."),
    ("p",
     "Deux familles de modèles coexistent. Les modèles binaires considèrent chaque allèle comme présent ou absent ; "
     "ils sont simples mais ignorent l'information de hauteur de pic. Les modèles continus exploitent les hauteurs, "
     "modélisent le stutter et la dégradation, et calculent un LR pour des mélanges complexes. STRmix et EuroForMix "
     "appartiennent à cette seconde famille. Ils sont puissants mais complexes à paramétrer et à valider."),
    ("h2", "2.4 Logiciels existants"),
    ("table", ["Outil", "Rôle", "Apports", "Limites pour ce projet"], [
        ["CODIS", "Base nationale de profils", "Recherche de correspondances à grande échelle", "Pas un outil de calcul de LR, accès restreint"],
        ["STRmix", "Interprétation de mélanges", "Modèle continu, stutter, dégradation", "Commercial, paramétrage lourd, boîte noire pour un étudiant"],
        ["EuroForMix", "LR et mélanges", "Open source, modèles probabilistes", "Prise en main complexe, orienté utilisateur expert"],
        ["LRmix Studio", "LR sur profils et mélanges", "Pédagogique, open source", "Modèle binaire, pas de module web"],
        ["GenoProof", "Calculs de parenté et d'identité", "Interface dédiée, nombreux cas", "Commercial, non extensible"],
    ], "Principaux outils du domaine et positionnement du projet."),
    ("p",
     "Ces outils constituent la référence métier. CELL-ID AI ne prétend pas les remplacer : il en reprend les "
     "principes publics (LR, correction theta, statuts par locus) dans un cadre pédagogique, transparent et "
     "modifiable. Cette transparence est un avantage pour l'apprentissage : chaque étape du calcul est visible."),
    ("h2", "2.5 Apprentissage automatique en criminalistique"),
    ("p",
     "L'apprentissage automatique est utilisé en criminalistique pour la déconvolution de mélanges, la calibration "
     "de scores, la détection d'anomalies ou l'aide à la décision. Les approches récentes explorent l'inférence sans "
     "vraisemblance et les réseaux de neurones pour estimer des paramètres complexes. Ces méthodes peuvent améliorer "
     "la performance, mais elles posent des questions spécifiques : risques de biais, opacité, circularité des "
     "évaluations et acceptabilité devant une cour."),
    ("p",
     "Un classifieur entraîné et testé sur le même simulateur peut afficher une exactitude quasi parfaite sans aucune "
     "valeur prédictive réelle. C'est pourquoi ce projet impose un test externe : entraînement sur un simulateur et "
     "une population, test sur un autre simulateur et une autre population. Ce protocole, plus exigeant, produit des "
     "chiffres moins spectaculaires mais plus crédibles."),
    ("h2", "2.6 Positionnement de CELL-ID AI"),
    ("p",
     "CELL-ID AI se situe à l'intersection de trois domaines : la bio-informatique (calcul du LR), le génie logiciel "
     "(application web, base de données, sécurité) et l'apprentissage automatique (classification d'incertitude). "
     "Son originalité n'est pas d'inventer un nouvel algorithme, mais d'articuler ces briques dans un système complet, "
     "documenté et évalué honnêtement. Il assume explicitement ses limites et fait du refus de conclure une "
     "fonctionnalité de première classe."),

    # =====================================================================
    # Chapitre 3
    # =====================================================================
    ("h1", "Chapitre 3 — Analyse des besoins"),
    ("h2", "3.1 Acteurs"),
    ("table", ["Acteur", "Rôle", "Droits"], [
        ["Visiteur", "Découvre la plateforme", "Consulter la page publique, créer un compte"],
        ["Utilisateur", "Réalise les analyses", "Gérer ses profils et analyses, exporter les rapports"],
        ["Administrateur", "Supervise le système", "Accès complet, gestion des comptes"],
        ["Laboratoire", "Fournit les profils", "Source externe des données, hors plateforme"],
        ["Jury", "Évalue le projet", "Consulter le code, les documents et la démonstration"],
    ], "Acteurs et droits."),
    ("h2", "3.2 Exigences fonctionnelles"),
    ("table", ["ID", "Exigence", "Description", "Priorité"], [
        ["EF01", "Authentification", "Inscription, connexion, déconnexion, mot de passe haché", "Haute"],
        ["EF02", "Gestion des profils", "Créer, consulter, rechercher et supprimer un profil STR", "Haute"],
        ["EF03", "Saisie des vingt loci", "Formulaire par locus avec validation du format", "Haute"],
        ["EF04", "Validation", "Rejet des allèles hors plage et des profils vides", "Haute"],
        ["EF05", "Comparaison", "Comparer deux profils et calculer le statut par locus", "Haute"],
        ["EF06", "Rapport de vraisemblance", "Calcul du log10(LR) avec correction theta", "Haute"],
        ["EF07", "Verdict", "Classer le résultat et permettre le refus de conclure", "Haute"],
        ["EF08", "Module IA", "Afficher une classe prédite et sa confiance (expérimental)", "Moyenne"],
        ["EF09", "Rapport PDF", "Exporter un rapport complet et daté", "Haute"],
        ["EF10", "Historique", "Lister les analyses et leurs résultats", "Moyenne"],
        ["EF11", "Tableau de bord", "Afficher les indicateurs et la répartition des verdicts", "Moyenne"],
        ["EF12", "API JSON", "Exposer les loci, populations, métriques et l'analyse", "Moyenne"],
        ["EF13", "Journal d'audit", "Tracer connexions, créations, suppressions et analyses", "Moyenne"],
    ], "Exigences fonctionnelles."),
    ("h2", "3.3 Exigences non fonctionnelles"),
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
    ], "Exigences non fonctionnelles."),
    ("h2", "3.4 Cas d'utilisation"),
    ("p",
     "Les cas d'utilisation couvrent le parcours complet, de la création de compte à l'export du rapport. Les cas "
     "UC04 (comparer deux profils), UC05 (lire le verdict) et UC07 (exporter le PDF) constituent le cœur du système. "
     "Les relations d'inclusion traduisent la dépendance entre comparaison, verdict et anomalies."),
    ("figure", "docs/uml/cas_utilisation.png", 16.2,
     "Diagramme de cas d'utilisation de la plateforme."),
    ("h2", "3.5 Contraintes"),
    ("bullets", [
        "Environnement de développement : macOS, Python 3.13, MySQL 8+.",
        "Application web FastAPI avec rendu serveur Jinja2 et Bootstrap.",
        "Aucune donnée personnelle réelle : profils synthétiques et fréquences publiques.",
        "Dépendances épinglées et scripts d'initialisation pour la reproductibilité.",
        "Le système doit pouvoir refuser de conclure.",
    ]),

    # =====================================================================
    # Chapitre 4
    # =====================================================================
    ("h1", "Chapitre 4 — Conception"),
    ("h2", "4.1 Architecture logique"),
    ("p",
     "L'application suit une architecture en trois couches. La couche de présentation rend des pages HTML avec "
     "Jinja2 et Bootstrap. La couche métier regroupe l'authentification, le service d'analyse, la génération de "
     "rapports et le chargement des fréquences. La couche de données s'appuie sur MySQL via SQLAlchemy. Le cœur "
     "scientifique est isolé dans le package cellid, réutilisable indépendamment du web."),
    ("p",
     "Cette séparation facilite les tests : le cœur scientifique peut être évalué sans serveur, et les tests web "
     "utilisent une base SQLite isolée. Elle permet aussi de remplacer un composant sans réécrire les autres."),
    ("figure", "docs/figures/fig_architecture.png", 16.2,
     "Architecture logique : présentation, métier, données et cœur scientifique."),
    ("h2", "4.2 Modèle de données"),
    ("p",
     "Le modèle comporte onze tables. Un individu possède un ou plusieurs échantillons ; un échantillon possède un "
     "ou plusieurs profils ; un profil contient un génotype par locus. Les fréquences alléliques sont rattachées à un "
     "locus et à une population. Une analyse relie deux profils, un utilisateur, des résultats par locus et des "
     "anomalies. Un journal d'audit trace les actions sensibles."),
    ("figure", "docs/uml/mld.png", 16.2,
     "Modèle logique de données : onze tables et clés étrangères."),
    ("h2", "4.3 Règles de gestion"),
    ("bullets", [
        "RG1 : un génotype est unique par couple (profil, locus).",
        "RG2 : une fréquence est unique par couple (locus, allèle, population).",
        "RG3 : un profil utilisé par une analyse ne peut pas être supprimé.",
        "RG4 : une analyse référence exactement deux profils.",
        "RG5 : les allèles sont stockés au dixième près pour gérer les microvariants.",
        "RG6 : le code anonyme d'un individu est unique.",
        "RG7 : les actions sensibles sont inscrites dans le journal d'audit.",
    ]),
    ("h2", "4.4 Diagramme de classes"),
    ("p",
     "Le diagramme de classes reprend les entités du modèle relationnel en y ajoutant les comportements principaux : "
     "exécution d'une analyse, comparaison d'un génotype, génération d'un rapport. Les cardinalités traduisent les "
     "règles de gestion : un profil possède jusqu'à vingt génotypes, une analyse produit jusqu'à vingt résultats."),
    ("figure", "docs/uml/classes.png", 16.2,
     "Diagramme de classes du domaine."),
    ("h2", "4.5 Diagramme de séquence"),
    ("p",
     "Le scénario de comparaison mobilise le navigateur, FastAPI, le service d'analyse, le cœur cellid, le modèle IA "
     "et MySQL. Le service charge les profils et les fréquences, calcule le LR locus par locus, obtient une prédiction "
     "IA, persiste l'analyse et renvoie une redirection vers la page de résultat. L'export PDF réutilise les données "
     "persistées, ce qui garantit la cohérence entre l'écran et le rapport."),
    ("figure", "docs/uml/sequence.png", 15.2,
     "Diagramme de séquence : comparer deux profils et produire le rapport."),
    ("h2", "4.6 Choix technologiques"),
    ("table", ["Besoin", "Choix", "Justification"], [
        ["Framework web", "FastAPI", "Léger, typé, documentation OpenAPI automatique, bon support asynchrone"],
        ["Base de données", "MySQL 8", "Relationnel robuste, contraintes, largement déployé"],
        ["ORM", "SQLAlchemy 2", "Modèles typés, portabilité SQLite pour les tests"],
        ["Templates", "Jinja2 + Bootstrap", "Rendu serveur simple, pages liées, responsive"],
        ["Calcul scientifique", "NumPy", "Simulations et statistiques rapides"],
        ["Machine learning", "scikit-learn", "Forêt aléatoire et régression logistique, API stable"],
        ["Rapports", "ReportLab", "PDF natif, mise en page contrôlée, sans dépendance navigateur"],
        ["Tests", "pytest + TestClient", "Tests unitaires et d'intégration, base isolée"],
        ["Déploiement", "Docker, Render", "Portabilité et mise en ligne reproductible"],
    ], "Choix technologiques et justifications."),
    ("h2", "4.7 Conception de la sécurité"),
    ("p",
     "La sécurité repose sur quatre piliers. Les mots de passe sont hachés avec scrypt et un sel aléatoire. Les "
     "sessions utilisent un cookie signé avec une clé secrète, SameSite=Lax et une durée de vie limitée. Chaque "
     "formulaire d'écriture porte un jeton CSRF. Enfin, un journal d'audit conserve la trace des actions sensibles. "
     "Les pages privées sont protégées par une dépendance d'authentification qui redirige vers la connexion."),

    # =====================================================================
    # Chapitre 5
    # =====================================================================
    ("h1", "Chapitre 5 — Méthodologie scientifique"),
    ("h2", "5.1 Données de fréquences alléliques"),
    ("p",
     "Les fréquences alléliques sont indispensables au calcul du LR : elles décrivent la probabilité d'observer un "
     "allèle dans une population de référence. Obtenir des données réelles est difficile, car les profils individuels "
     "sont protégés. En revanche, les fréquences agrégées sont publiques et publiées par la communauté scientifique. "
     "Le projet utilise celles du package norSTR, développé par Magnus Dehli Vigeland et distribué sur le CRAN."),
    ("p",
     "Deux jeux de données 2023 ont été retenus : EuropaDB pour la population européenne et NorskDB pour la population "
     "norvégienne. Ils couvrent les vingt loci CODIS et incluent les microvariants. Les fichiers sont conservés dans "
     "le dossier data/ et chargés au démarrage de l'application."),
    ("table", ["Population", "Source", "Loci", "Fréquences", "Usage"], [
        ["Europe (norSTR 2023)", "EuropaDB_v2023.txt", "20", "Europe", "Référence par défaut, entraînement IA"],
        ["Norvège (norSTR 2023)", "NorskDB_v2023.txt", "20", "Norvège", "Test externe du module IA"],
    ], "Jeux de données de fréquences alléliques."),
    ("p",
     "Au total, 514 fréquences sont stockées pour les deux populations. Chaque locus possède ses propres allèles, "
     "dont la somme des fréquences vaut 1. La figure ci-dessous montre la distribution des fréquences et le nombre "
     "d'allèles observés par locus pour la population européenne."),
    ("figure", "docs/figures/fig_frequences.png", 16.4,
     "Distribution des fréquences et nombre d'allèles par locus (Europe)."),
    ("p",
     "Deux précautions sont prises. D'une part, les allèles absents de la table reçoivent une fréquence plancher de "
     "0,002 : cela évite une division par zéro et limite l'effet d'un allèle rare non échantillonné. D'autre part, "
     "la population utilisée est explicitement associée à chaque analyse, car un LR calculé avec les mauvaises "
     "fréquences n'a pas de sens."),
    ("h2", "5.2 Préparation et validation des données"),
    ("p",
     "Les fichiers norSTR sont des fichiers texte structurés : un nom de locus, puis des couples allèle-fréquence. "
     "Le parseur lit chaque ligne, ignore les séparateurs et convertit les valeurs en nombres flottants. Les vingt "
     "loci du référentiel sont ensuite insérés dans la table locus, et les fréquences dans la table "
     "frequence_allelique, avec une contrainte d'unicité sur (locus, allèle, population)."),
    ("p",
     "Les profils saisis sont validés à deux niveaux. Le formulaire vérifie le format (deux allèles séparés par une "
     "barre oblique, allèle manquant, échec). Le service vérifie que chaque allèle appartient à la plage du locus. "
     "Un profil vide ou entièrement illisible est rejeté. Les microvariants sont acceptés et stockés au dixième."),
    ("h2", "5.3 Rapport de vraisemblance par locus"),
    ("p",
     "Pour chaque locus, le système compare les deux génotypes. Lorsque les deux génotypes sont identiques, la "
     "concordance est considérée comme acquise sous Hp (probabilité 1). Sous Hd, la probabilité d'observer le même "
     "génotype par hasard est la probabilité de rencontre calculée avec les fréquences corrigées. La contribution "
     "au LR vaut donc l'inverse de cette probabilité."),
    ("bullets", [
        "Hétérozygote AB : LR = 1 / P(AB), avec P(AB) selon la formule de Balding-Nichols.",
        "Homozygote AA : LR = 1 / P(AA), avec la formule corrigée correspondante.",
        "Le LR total est le produit des LR par locus ; le système affiche log10(LR).",
        "Un locus sans donnée ne contribue pas et réduit le nombre de loci comparés.",
    ]),
    ("p",
     "La correction theta = 0,01 réduit le LR par rapport à un calcul naïf, ce qui est prudent. Le modèle suppose "
     "que les deux profils proviennent de la même sous-population ; c'est une hypothèse simplificatrice."),
    ("h2", "5.4 Modèle de mutation et divergences"),
    ("p",
     "Une divergence entre deux profils n'est pas neutre. Si les deux profils proviennent réellement de la même "
     "personne, une différence à un locus ne peut s'expliquer que par une mutation germinale, une erreur technique "
     "ou un cas rare de mosaïcisme. Sous Hd, la probabilité d'observer le génotype de l'autre profil est simplement "
     "sa probabilité dans la population."),
    ("p",
     "Le système introduit donc un taux de mutation mu = 0,002, ordre de grandeur usuel pour les STR. Pour k allèles "
     "non partagés, la contribution du locus divergent vaut approximativement mu puissance k, divisé par la "
     "probabilité du génotype observé. Cette contribution est généralement inférieure à 1 : une divergence est une "
     "preuve négative, pas une simple absence d'information."),
    ("p",
     "Cette correction a été ajoutée après un test révélateur : sans elle, deux personnes différentes pouvaient "
     "obtenir un log10(LR) positif, ce qui est scientifiquement faux. Avec le modèle de mutation, le même cas produit "
     "un log10(LR) de -26,88, cohérent avec une exclusion."),
    ("h2", "5.5 Allèles manquants et locus partiels"),
    ("p",
     "Lorsqu'un allèle est manquant, le locus est dit partiel. Si l'allèle observé est compatible avec le profil "
     "complet, le locus est considéré comme compatible. La contribution au LR utilise la probabilité qu'un allèle "
     "au moins soit observé, soit 1 - (1 - p) au carré pour un homozygote potentiel. Si l'allèle observé est "
     "incompatible, une mutation suffit et la contribution devient mu / p, généralement négative."),
    ("p",
     "Le taux de drop-out est calculé comme la proportion de loci partiels parmi les loci comparés. Au-delà de 20 %, "
     "le classifieur à règles propose la classe « dégradé »."),
    ("h2", "5.6 Partage d'allèles et score z"),
    ("p",
     "En complément du LR, le système calcule le partage d'allèles identiques par état (IBS) : pour chaque locus, "
     "il compte le nombre d'allèles communs aux deux génotypes. La moyenne observée est comparée à une distribution "
     "de référence obtenue en simulant des paires de personnes non apparentées à partir des mêmes fréquences. Le "
     "score z mesure l'écart à cette référence."),
    ("p",
     "Ce score ne remplace pas le LR. Il sert d'indicateur de cohérence et alimente le module IA. Il est également "
     "utile pour distinguer un lien de parenté d'une simple exclusion : dans un cas parent-enfant, les profils "
     "partagent au moins un allèle à chaque locus, ce qui produit un IBS élevé."),
    ("h2", "5.7 Statuts, verdicts et seuils"),
    ("p",
     "Chaque locus reçoit un statut : concordant, compatible, divergent, mixte ou sans donnée. Le verdict global "
     "combine le nombre de loci, les divergences, les mélanges et le LR. Les seuils sont explicites et documentés "
     "dans le code."),
    ("table", ["Condition", "Verdict", "Libellé"], [
        ["Moins de 8 loci comparés", "insufficient", "Données insuffisantes pour conclure"],
        ["Mélanges sur au moins 30 % des loci", "mixed", "Échantillon mixte : contamination probable"],
        ["Aucune divergence et log10(LR) >= 9", "strong", "Concordance forte"],
        ["Aucune divergence et log10(LR) < 9", "probable", "Concordance probable, pouvoir limité"],
        ["Une divergence et log10(LR) >= 8", "one_divergence", "Mutation ou erreur technique possible"],
        ["Au moins deux divergences, un allèle partagé par locus", "kinship", "Lien de parenté possible"],
        ["Autres cas", "exclusion", "Exclusion : profils non concordants"],
    ], "Règles de décision et seuils du verdict."),
    ("p",
     "Le seuil de 8 loci est une limite de prudence, pas une norme. En pratique, les laboratoires travaillent avec "
     "des profils plus complets. Le seuil de 30 % pour les mélanges est également une heuristique : un mélange peut "
     "être détecté avec moins de loci si les proportions sont déséquilibrées."),
    ("h2", "5.8 Module d'apprentissage automatique"),
    ("p",
     "Le module IA ne remplace pas le LR. Il sert d'indicateur d'incertitude : à partir de treize variables dérivées "
     "de l'analyse, il prédit une classe parmi six. Deux modèles sont comparés : une régression logistique et une "
     "forêt aléatoire. Les variables sont toutes calculées à partir du résultat de comparaison, sans accès aux "
     "données brutes."),
    ("table", ["Variable", "Description"], [
        ["n_compared", "Nombre de loci comparés"],
        ["mismatch", "Nombre de loci divergents"],
        ["partial", "Nombre de loci partiels"],
        ["mixture", "Nombre de loci mixtes"],
        ["nodata", "Nombre de loci sans donnée"],
        ["mismatch_rate", "Proportion de loci divergents"],
        ["partial_rate", "Proportion de loci partiels"],
        ["mixture_rate", "Proportion de loci mixtes"],
        ["log10_lr", "Rapport de vraisemblance global"],
        ["lr_per_locus", "LR moyen par locus"],
        ["mean_ibs", "Partage d'allèles moyen"],
        ["z_ibs", "Écart standardisé à la référence"],
        ["kin_ratio", "Proportion de loci compatibles avec un lien de parenté"],
    ], "Les treize variables du module IA."),
    ("p",
     "Les classes sont : même personne, même personne avec ADN dégradé, même personne avec mutation, personnes "
     "différentes, parent-enfant et échantillon contaminé. Les données d'entraînement sont produites par un "
     "simulateur interne (A) fondé sur les fréquences européennes. Les données de test externe sont produites par un "
     "simulateur plus réaliste (B), avec hauteurs de pics, dégradation dépendante de la taille, seuil de détection, "
     "allèles parasites, mélanges partiels et une population norvégienne distincte."),
    ("p",
     "Ce protocole évite la circularité : le modèle n'est jamais évalué sur les données qui ont servi à le générer. "
     "Une validation croisée stratifiée à cinq plis complète l'évaluation interne. Les graines aléatoires sont fixées "
     "pour rendre l'expérience reproductible."),
    ("h2", "5.9 Limites de la méthode"),
    ("bullets", [
        "Le modèle de mutation est volontairement simple : un taux constant, sans dépendance au locus.",
        "Le stutter n'est pas modélisé dans le LR, même s'il est présent dans le simulateur externe.",
        "Les mélanges ne sont pas déconvolués : ils déclenchent un verdict dédié.",
        "La valeur theta est fixe et ne dépend pas de la population réelle.",
        "Le posteriori suppose un prior de 50/50, rarement réaliste en pratique.",
        "Les fréquences proviennent d'échantillons publics dont la taille et la couverture varient.",
    ]),

    # =====================================================================
    # Chapitre 6
    # =====================================================================
    ("h1", "Chapitre 6 — Implémentation"),
    ("h2", "6.1 Structure du code"),
    ("table", ["Composant", "Rôle"], [
        ["app/main.py", "Routes HTTP, pages, API, orchestration"],
        ["app/models.py", "Onze tables SQLAlchemy et relations"],
        ["app/database.py", "Moteur, sessions, création des tables"],
        ["app/security.py", "Hachage scrypt, sessions, CSRF, dépendances"],
        ["app/services/analysis_service.py", "Comparaison, persistance, prédiction IA"],
        ["app/services/frequencies.py", "Chargement et résumé des fréquences"],
        ["app/services/reports.py", "Génération du PDF ReportLab"],
        ["app/services/seed.py", "Fréquences réelles et profils de démonstration"],
        ["cellid/analysis.py", "LR, Balding-Nichols, statuts, verdicts"],
        ["cellid/features.py", "Variables du module IA"],
        ["cellid/simulate.py", "Simulateurs A et B"],
        ["cellid/loci.py", "Référentiel des vingt loci CODIS"],
    ], "Organisation des modules."),
    ("p",
     "Le package cellid ne dépend ni de FastAPI ni de SQLAlchemy. Il peut être importé dans un notebook ou un script "
     "d'évaluation. Cette indépendance est vérifiée par les tests unitaires, qui appellent directement compare() "
     "sans passer par le web."),
    ("h2", "6.2 Base de données MySQL"),
    ("p",
     "La base cell_id_ai est créée avec le jeu de caractères utf8mb4. Les tables sont générées par SQLAlchemy, puis "
     "un script exporte le DDL dans db/schema.sql. Les contraintes d'unicité et les index sont déclarés dans les "
     "modèles, ce qui garantit la cohérence entre le code et le schéma."),
    ("code",
     "CREATE TABLE genotype (\n  id INTEGER PRIMARY KEY AUTO_INCREMENT,\n  profil_id INTEGER NOT NULL,\n  locus_id INTEGER NOT NULL,\n  allele1 DECIMAL(5,1) NULL,\n  allele2 DECIMAL(5,1) NULL,\n  raw VARCHAR(60) NULL,\n  statut ENUM('complet','allele_manquant','echec','mixte') NOT NULL,\n  UNIQUE (profil_id, locus_id),\n  FOREIGN KEY (profil_id) REFERENCES profil(id) ON DELETE CASCADE\n);",
     "Extrait du schéma MySQL : table genotype."),
    ("p",
     "La colonne raw conserve la chaîne d'origine lorsque le génotype contient plus de deux allèles, ce qui permet "
     "de restituer un mélange sans perte d'information. Le script d'initialisation crée les tables, charge les "
     "fréquences, insère le compte de démonstration et génère sept profils synthétiques à partir des fréquences "
     "réelles."),
    ("h2", "6.3 Authentification et sécurité"),
    ("p",
     "Les mots de passe sont hachés avec scrypt, un algorithme volontairement coûteux qui résiste aux attaques par "
     "force brute. Le format stocké inclut les paramètres et le sel, ce qui permet de faire évoluer le coût sans "
     "casser les comptes existants. Les sessions sont signées avec itsdangerous ; un cookie non signé ou expiré est "
     "rejeté."),
    ("p",
     "Chaque formulaire d'écriture contient un jeton CSRF vérifié côté serveur. Les routes privées utilisent une "
     "dépendance d'authentification qui redirige vers /login avec un paramètre next. Le journal d'audit enregistre "
     "les connexions, les créations et suppressions de profils, ainsi que les analyses."),
    ("h2", "6.4 Parcours web"),
    ("table", ["URL", "Description"], [
        ["/", "Présentation publique"],
        ["/login, /register", "Authentification"],
        ["/dashboard", "Indicateurs et analyses récentes"],
        ["/profiles", "Liste et recherche des profils"],
        ["/profiles/new", "Saisie d'un profil sur vingt loci"],
        ["/profiles/{id}", "Détail et qualité d'un profil"],
        ["/analyses", "Historique des analyses"],
        ["/analyses/new", "Comparaison de deux profils"],
        ["/analyses/{id}", "Verdict, LR, détail par locus, anomalies, IA"],
        ["/analyses/{id}/report.pdf", "Rapport PDF"],
        ["/docs", "Documentation OpenAPI"],
    ], "Pages principales de l'application."),
    ("p",
     "L'interface est volontairement sobre : navigation persistante, cartes, tableaux, badges de verdict et barres "
     "de qualité. Les couleurs distinguent les concordances (vert), les avertissements (ambre) et les exclusions "
     "(rouge). Les pages sont responsives et utilisent Bootstrap."),
    ("h2", "6.5 Service d'analyse"),
    ("p",
     "Le service run_analysis() orchestre l'ensemble. Il charge les deux profils, récupère les fréquences de la "
     "population choisie, appelle compare(), obtient une prédiction IA, puis persiste l'analyse, les résultats par "
     "locus et les anomalies. Les fréquences sont mises en cache au niveau du processus pour éviter de reconstruire "
     "la table à chaque requête."),
    ("p",
     "Les anomalies sont générées à partir des statuts : perte d'allèle, mélange, divergence, compatibilité "
     "parent-enfant, données insuffisantes. Chaque anomalie possède un type, une gravité et un message lisible. "
     "L'interface les affiche avec un code couleur, et le PDF les reprend."),
    ("h2", "6.6 Rapport PDF"),
    ("p",
     "Le rapport est produit avec ReportLab, sans passer par un navigateur. Il contient l'en-tête, les métadonnées de "
     "l'analyse, le verdict, les indicateurs, le tableau des vingt loci, les anomalies et les limites. Les valeurs "
     "non applicables sont remplacées par un tiret et une explication. Le fichier est généré à la demande, ce qui "
     "garantit qu'il reflète l'état courant de la base."),
    ("h2", "6.7 API JSON"),
    ("table", ["Endpoint", "Méthode", "Description"], [
        ["/health", "GET", "Sonde de santé"],
        ["/api/loci", "GET", "Liste des vingt loci"],
        ["/api/populations", "GET", "Populations disponibles"],
        ["/api/metrics", "GET", "Métriques du module IA"],
        ["/api/analyze", "POST", "Analyse de deux profils fournis en JSON"],
    ], "Endpoints de l'API."),
    ("p",
     "L'API est documentée automatiquement par FastAPI sur /docs. L'endpoint /api/analyze permet d'intégrer le "
     "calcul dans un autre outil, par exemple un notebook ou un script de validation."),
    ("h2", "6.8 Déploiement et reproductibilité"),
    ("p",
     "Le projet fournit un fichier requirements.txt épinglé, un script d'initialisation, un Dockerfile, un Procfile "
     "et un fichier render.yaml. Les tests utilisent une base SQLite isolée et ne touchent jamais la base MySQL de "
     "démonstration. Les graines aléatoires sont fixées pour les simulations et l'entraînement."),
    ("code",
     "python3.13 -m venv .venv\nsource .venv/bin/activate\npip install -r requirements.txt\ncp .env.example .env\npython scripts/init_db.py\nuvicorn app.main:app --host 127.0.0.1 --port 8000",
     "Procédure d'installation locale."),
    ("h2", "6.9 Performances mesurées"),
    ("p",
     "Les mesures ont été réalisées sur le poste de développement, avec les vingt loci et les fréquences chargées. "
     "La comparaison complète, hors accès base, prend environ 0,06 ms en moyenne sur 200 itérations. La prédiction "
     "IA, une fois le modèle chargé, prend environ 24 ms, et la génération du rapport PDF environ 2,5 ms. Ces valeurs "
     "restent très inférieures à l'exigence de deux secondes par analyse."),
    ("table", ["Opération", "Temps moyen", "Conditions"], [
        ["Comparaison LR (20 loci)", "0,06 ms", "200 itérations, fréquences en cache"],
        ["Prédiction IA", "24 ms", "Forêt aléatoire chargée en mémoire"],
        ["Génération PDF", "2,5 ms", "ReportLab, 20 loci, analyse complète"],
    ], "Temps mesurés sur le poste de développement."),

    # =====================================================================
    # Chapitre 7
    # =====================================================================
    ("h1", "Chapitre 7 — Évaluation et résultats"),
    ("h2", "7.1 Protocole d'évaluation"),
    ("p",
     "L'évaluation combine trois niveaux. Les tests unitaires vérifient les formules et les cas limites. Les tests "
     "d'intégration parcourent l'application avec un client HTTP et une base isolée. Les scénarios métier comparent "
     "les sept profils de démonstration et vérifient que chaque verdict correspond à l'attendu. Enfin, le module IA "
     "est évalué sur un jeu externe, jamais utilisé pour l'entraînement."),
    ("h2", "7.2 Profils de démonstration"),
    ("table", ["ID", "Profil", "Scénario"], [
        ["1", "Sujet A — référence (joue)", "Profil de référence"],
        ["2", "Sujet A — second prélèvement (sang)", "Même personne, autre tissu"],
        ["3", "Sujet B — joue", "Personne différente"],
        ["4", "Enfant du sujet A", "Lien de parenté"],
        ["5", "Sujet C — ADN dégradé", "Allèles manquants"],
        ["6", "Sujet D — échantillon contaminé", "Mélange de deux profils"],
        ["7", "Sujet A — mutation sur un locus", "Une divergence isolée"],
    ], "Profils synthétiques fournis avec l'application."),
    ("p",
     "Tous les profils sont générés à partir des fréquences européennes avec une graine fixée. Le profil 2 partage "
     "exactement le génotype du profil 1 ; le profil 7 en diffère sur un seul allèle ; le profil 6 combine deux "
     "contributeurs ; le profil 5 perd des allèles de façon aléatoire."),
    ("h2", "7.3 Résultats des comparaisons"),
    ("table", ["Comparaison", "Verdict", "Divergences", "log10(LR)", "Lecture"], [
        ["1 vs 2", "Concordance forte", "0", "+22,40", "Même personne"],
        ["1 vs 3", "Exclusion", "14", "-26,88", "Personnes différentes"],
        ["1 vs 4", "Lien de parenté", "17", "non applicable", "Parent-enfant"],
        ["1 vs 5", "Concordance forte", "0", "+16,79", "Même personne, partiel"],
        ["1 vs 6", "Échantillon mixte", "4", "non applicable", "Contamination"],
        ["1 vs 7", "Une divergence", "1", "+19,83", "Mutation probable"],
    ], "Résultats des six comparaisons avec le profil de référence."),
    ("p",
     "La figure ci-dessous présente les LR applicables. Les cas de parenté et de mélange en sont exclus, car le LR "
     "d'identité n'y répond pas à la bonne question."),
    ("figure", "docs/figures/fig_lr.png", 16.4,
     "log10(LR) des comparaisons applicables."),
    ("h2", "7.4 Analyse des cas"),
    ("bullets", [
        "1 vs 2 : aucune divergence sur 20 loci, LR très élevé. Le changement de tissu ne modifie pas le profil.",
        "1 vs 3 : quatorze divergences, LR négatif. L'exclusion est nette et cohérente.",
        "1 vs 4 : de nombreuses divergences, mais au moins un allèle partagé à chaque locus. Le système conclut à un lien de parenté et n'affiche pas de LR d'identité.",
        "1 vs 5 : deux loci sans donnée et sept loci partiels, mais aucune divergence. Le LR reste élevé, avec une réserve sur la qualité.",
        "1 vs 6 : quatre loci mixtes sur vingt, au-delà du seuil de 30 %. Le système refuse de conclure à une identité.",
        "1 vs 7 : une seule divergence, LR supérieur au seuil de 8. Le verdict propose une mutation ou une erreur technique.",
    ]),
    ("p",
     "Ces résultats valident le comportement attendu : le système ne se contente pas de maximiser un score, il "
     "adapte son verdict à la nature des données. Le cas 1 vs 7 est particulièrement instructif : une divergence "
     "unique ne détruit pas la concordance, mais elle empêche de conclure à une identité parfaite."),
    ("h2", "7.5 Tests automatisés"),
    ("table", ["Type", "Contenu", "Nombre"], [
        ["Unitaire", "LR homozygote et hétérozygote, parse, mélange, drop-out, profils identiques et différents", "8"],
        ["Intégration web", "Santé, page publique, protection, connexion, dashboard, profils, analyses, PDF, API", "9"],
        ["Total", "Exécutés avec pytest", "17"],
    ], "Répartition des tests automatisés."),
    ("p",
     "Les dix-sept tests passent. Ils couvrent notamment le cas d'une exclusion, qui doit produire un LR négatif, "
     "et le cas d'un profil dégradé, qui ne doit pas être confondu avec une exclusion. Les tests web utilisent une "
     "base SQLite isolée, ce qui évite de polluer la base de démonstration."),
    ("h2", "7.6 Résultats du module IA"),
    ("p",
     "Le modèle a été entraîné sur 5 400 paires simulées avec les fréquences européennes, puis testé sur 1 500 "
     "paires générées par le simulateur externe avec les fréquences norvégiennes. Les résultats sont les suivants."),
    ("table", ["Approche", "Test interne Europe", "Test externe Norvège"], [
        ["Règles", "89,9 %", "90,6 %"],
        ["Régression logistique", "99,7 %", "89,7 %"],
        ["Forêt aléatoire", "99,9 %", "90,1 %"],
    ], "Exactitude des approches en test interne et externe."),
    ("figure", "docs/figures/fig_ia.png", 16.2,
     "Exactitude du module IA en test interne et externe."),
    ("p",
     "Le contraste est net : les modèles affichent une exactitude quasi parfaite en test interne, puis chutent "
     "autour de 90 % en test externe. Cet écart révèle la circularité du test interne : les données de test "
     "ressemblent trop aux données d'entraînement. Sur le test externe, l'IA ne dépasse pas les règles.",),
    ("p",
     "Ce résultat négatif est la principale leçon du projet. Il ne justifie pas de supprimer l'IA, mais interdit de "
     "la présenter comme meilleure que les règles. Dans l'application, le module est donc étiqueté « expérimental » "
     "et présenté comme un indicateur d'incertitude, jamais comme un décideur."),
    ("h2", "7.7 Vérifications de sécurité"),
    ("bullets", [
        "Les mots de passe ne sont jamais stockés en clair ; le hash scrypt inclut un sel aléatoire.",
        "Une requête POST sans jeton CSRF est rejetée.",
        "Une page privée consultée sans session redirige vers la connexion.",
        "Un profil utilisé par une analyse ne peut pas être supprimé.",
        "Le journal d'audit conserve la trace des connexions et des analyses.",
    ]),
    ("h2", "7.8 Limites de l'évaluation"),
    ("p",
     "Les scénarios de démonstration sont peu nombreux et générés par le même simulateur que celui utilisé pour "
     "l'entraînement interne. Ils valident le comportement du logiciel, pas sa valeur judiciaire. Les performances "
     "du LR n'ont pas été comparées à celles d'un laboratoire accrédité, et les mélanges ne sont pas déconvolués. "
     "Ces limites sont assumées et discutées au chapitre suivant."),

    # =====================================================================
    # Chapitre 8
    # =====================================================================
    ("h1", "Chapitre 8 — Discussion, limites et perspectives"),
    ("h2", "8.1 Apports du projet"),
    ("p",
     "Le premier apport est logiciel : une application complète, fonctionnelle et déployable, avec une base MySQL, "
     "une authentification, des profils, des analyses, un historique, une API et des rapports PDF. Le deuxième "
     "apport est scientifique : un LR transparent, corrigé pour la sous-structure, enrichi d'un modèle de mutation "
     "et accompagné d'indicateurs de qualité. Le troisième apport est méthodologique : une évaluation honnête du "
     "module IA, qui montre les limites d'un test interne et l'intérêt d'un test externe."),
    ("p",
     "Le projet démontre aussi qu'il est possible de travailler sur des données réalistes sans données personnelles. "
     "Les fréquences publiques suffisent à générer des profils crédibles et à tester des scénarios variés. Cette "
     "démarche est reproductible et diffusable, ce qui est un avantage pour un projet pédagogique."),
    ("h2", "8.2 Limites scientifiques"),
    ("bullets", [
        "Le LR suppose des loci indépendants et une population homogène ; ces hypothèses sont simplificatrices.",
        "La correction theta est fixe et ne provient pas d'une estimation sur les données.",
        "Le modèle de mutation ne dépend ni du locus ni du sexe, et ignore les mutations multi-étapes.",
        "Le stutter, le drop-in et les artefacts de PCR ne sont pas modélisés dans le calcul.",
        "Les mélanges ne sont pas déconvolués : le système les détecte et refuse de conclure.",
        "Les seuils de verdict sont des heuristiques, pas des normes internationales.",
        "Le posteriori affiché suppose un prior de 50/50, ce qui n'a pas de sens juridique général.",
    ]),
    ("h2", "8.3 Éthique, droit et protection des données"),
    ("p",
     "Le projet ne collecte aucune donnée personnelle réelle. Les profils sont synthétiques, les codes sont "
     "anonymes, et les fréquences sont agrégées. Cette conception respecte l'esprit du RGPD : minimisation, finalité "
     "limitée, sécurité et transparence. Elle ne dispense pas d'une analyse juridique pour un usage réel, car l'ADN "
     "reste une donnée sensible au sens du règlement."),
    ("p",
     "Sur le plan éthique, l'outil affiche systématiquement ses limites et peut refuser de conclure. Il ne produit "
     "pas de probabilité de culpabilité et ne remplace pas l'expertise d'un laboratoire accrédité. Cette posture "
     "est essentielle : un logiciel qui affiche un LR sans contexte peut induire en erreur une cour ou un jury."),
    ("h2", "8.4 Perspectives"),
    ("bullets", [
        "Implémenter un modèle continu exploitant les hauteurs de pics et le stutter.",
        "Ajouter une déconvolution de mélanges avec estimation des proportions.",
        "Estimer theta par population à partir des données disponibles.",
        "Étendre le référentiel aux marqueurs Y-STR et à l'ADN mitochondrial.",
        "Valider le calcul avec un laboratoire accrédité sur des profils de référence.",
        "Ajouter une authentification API par jeton et une gestion fine des rôles.",
        "Internationaliser l'interface et produire des rapports multilingues.",
        "Déployer une instance publique permanente avec sauvegardes et supervision.",
    ]),

    # =====================================================================
    # Conclusion
    # =====================================================================
    ("h1", "Conclusion générale"),
    ("p",
     "CELL-ID AI avait un objectif ambitieux : couvrir toute la chaîne, de la notion biologique au rapport PDF, en "
     "passant par une base de données, un calcul de vraisemblance et un module d'apprentissage automatique. Cet "
     "objectif est atteint. L'application est fonctionnelle, testée, documentée et déployable. Elle permet de créer "
     "des profils, de les comparer, de lire un verdict, d'examiner chaque locus, de consulter les anomalies et "
     "d'exporter un rapport."),
    ("p",
     "Mais la véritable réussite n'est pas là. Elle est dans la capacité du système à dire « je ne peux pas "
     "conclure », à distinguer une parenté d'une identité, à signaler qu'un LR n'est pas applicable, et à reconnaître "
     "que son module IA n'apporte pas de gain sur des données réalistes. Cette honnêteté est plus difficile à "
     "construire qu'un score flatteur, et plus utile pour un jury."),
    ("p",
     "Le projet ouvre plusieurs perspectives : modélisation continue des mélanges, estimation de theta, validation "
     "en laboratoire, extension aux marqueurs uniparentaux. Il laisse surtout un cadre clair : des données publiques, "
     "un calcul transparent, des limites explicites et un refus assumé de l'argument d'autorité."),
    ("quote",
     "Un outil scientifique n'est pas celui qui donne toujours une réponse ; c'est celui qui sait quand il n'en a pas."),

    # =====================================================================
    # Bibliographie
    # =====================================================================
    ("h1", "Bibliographie"),
    ("bullets", [
        "Balding, D. J., & Nichols, R. A. (1994). DNA profile match probability calculation: how to allow for population stratification, relatedness, database selection and single bands. Forensic Science International, 64(2-3), 125-140.",
        "Bleka, O., Storvik, G., & Gill, P. (2016). EuroForMix: An open source software based on a continuous model to evaluate STR DNA profiles from a mixture of contributors with artefacts. Forensic Science International: Genetics, 21, 35-44.",
        "Breiman, L. (2001). Random Forests. Machine Learning, 45(1), 5-32.",
        "Bright, J.-A., et al. (2016). Developmental validation of STRmix, expert software for the interpretation of forensic DNA profiles. Forensic Science International: Genetics, 23, 64-73.",
        "Brinkmann, B., Klintschar, M., Neuhuber, F., Hühne, J., & Rolf, B. (1998). Mutation rate in human microsatellites: influence of the structure and length of the tandem repeat. American Journal of Human Genetics, 62(6), 1408-1415.",
        "Butler, J. M. (2015). Advanced Topics in Forensic DNA Typing: Interpretation. Academic Press.",
        "Butler, J. M. (2012). Fundamentals of Forensic DNA Typing. Academic Press.",
        "ENFSI (2016). Guideline for Evaluative Reporting in Forensic Science. European Network of Forensic Science Institutes.",
        "Evett, I. W., & Weir, B. S. (1998). Interpreting DNA Evidence: Statistical Genetics for Forensic Scientists. Sinauer Associates.",
        "Gill, P., Brenner, C. H., Buckleton, J. S., Carracedo, A., Krawczak, M., Mayr, W. R., Morling, N., Prinz, M., Schneider, P. M., & Weir, B. S. (2006). DNA commission of the International Society of Forensic Genetics: Recommendations on the interpretation of mixtures. Forensic Science International, 160(2-3), 90-101.",
        "Gill, P., Gusmão, L., Haned, H., Mayr, W. R., Morling, N., Parson, W., Prinz, M., Schneider, P. M., Staub, E., & Weir, B. S. (2012). DNA commission of the International Society of Forensic Genetics: Recommendations on the evaluation of STR typing results that may include drop-out and/or drop-in using probabilistic methods. Forensic Science International: Genetics, 6(6), 679-688.",
        "Haned, H., Slooten, K., & Gill, P. (2012). Exploratory data analysis for the interpretation of low template DNA mixtures. Forensic Science International: Genetics, 6(6), 762-774.",
        "Hares, D. R. (2015). Selection and implementation of expanded CODIS core loci in the United States. Forensic Science International: Genetics, 17, 33-34.",
        "Jobling, M. A., & Gill, P. (2004). Encoded evidence: DNA in forensic analysis. Nature Reviews Genetics, 5(10), 739-751.",
        "McKinney, W. (2010). Data structures for statistical computing in Python. Proceedings of the 9th Python in Science Conference, 56-61.",
        "NIST (2023). STRBase: Short Tandem Repeat DNA Internet Database. National Institute of Standards and Technology.",
        "Pedregosa, F., et al. (2011). Scikit-learn: Machine Learning in Python. Journal of Machine Learning Research, 12, 2825-2830.",
        "Vigeland, M. D. (2023). norSTR: Allele frequencies for 50 forensic STR markers. R package, CRAN.",
    ]),

    # =====================================================================
    # Annexes
    # =====================================================================
    ("h1", "Annexe A — Glossaire"),
    ("table", ["Terme", "Définition"], [
        ["ADN", "Acide désoxyribonucléique, support de l'information génétique"],
        ["Allèle", "Version d'un marqueur à un locus donné"],
        ["Balding-Nichols", "Modèle de correction de sous-structure des populations"],
        ["CODIS", "Ensemble de loci de référence utilisé aux États-Unis"],
        ["Drop-out", "Perte d'un allèle lors de l'analyse"],
        ["Drop-in", "Apparition d'un allèle parasite"],
        ["Génotype", "Combinaison des allèles observés"],
        ["IBS", "Partage d'allèles identiques par état"],
        ["Locus", "Position précise d'un marqueur sur un chromosome"],
        ["LR", "Rapport de vraisemblance entre deux hypothèses"],
        ["Microvariant", "Allèle de longueur non entière (ex. 9.3, 14.3)"],
        ["Stutter", "Produit d'amplification décalé d'une répétition"],
        ["STR", "Répétition courte en tandem"],
    ], "Glossaire des termes utilisés."),
    ("h1", "Annexe B — Guide de démonstration"),
    ("table", ["Élément", "Valeur"], [
        ["URL locale", "http://127.0.0.1:8000"],
        ["Documentation API", "http://127.0.0.1:8000/docs"],
        ["Compte de démonstration", "demo@cellid.ai"],
        ["Mot de passe", "demo1234"],
        ["Profils fournis", "7 (même personne, différent, parent-enfant, dégradé, contaminé, mutation)"],
    ], "Accès à la démonstration."),
    ("p",
     "Scénario conseillé pour la soutenance : se connecter, ouvrir le tableau de bord, comparer le profil 1 avec le "
     "profil 2 (concordance forte), puis avec le profil 3 (exclusion), le profil 4 (parenté), le profil 5 (dégradé), "
     "le profil 6 (mélange) et le profil 7 (mutation). Terminer par l'export PDF et la page /docs."),
    ("h1", "Annexe C — Extraits de code"),
    ("p",
     "Le calcul du LR est isolé dans cellid/analysis.py. L'extrait suivant montre la contribution d'un locus "
     "concordant et celle d'un locus divergent."),
    ("code",
     "if a[\"set\"] == b[\"set\"]:\n    if len(a[\"set\"]) == 1:\n        c = -math.log10(r_hom(freq(freqs, loc, a[\"set\"][0]), theta))\n    else:\n        c = -math.log10(r_het(freq(freqs, loc, a[\"set\"][0]),\n                              freq(freqs, loc, a[\"set\"][1]), theta))\nelse:\n    c = _mismatch_log10_lr(a, b, freqs, loc)",
     "Extrait simplifié du calcul par locus."),
    ("p",
     "Le service d'analyse persiste ensuite le résultat et les anomalies. La séparation entre le calcul et la "
     "persistance permet de tester le cœur scientifique sans base de données."),
]
