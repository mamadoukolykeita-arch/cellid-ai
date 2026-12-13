# Réalités du Mali — note méthodologique

Cette note documente la façon dont CELL-ID AI prend en compte le contexte malien :
quelle table de fréquences est utilisée, pourquoi, ce que cela change dans les calculs,
et ce que l'application ne peut pas faire. Elle est destinée à être lue avant tout usage
pédagogique ou professionnel.

> Application pédagogique. Aucune donnée personnelle réelle. Pas une expertise judiciaire.

---

## 1. Constat : pas de table STR malienne publiée

Une recherche bibliographique a été menée dans PubMed, Europe PMC, OpenAlex et Crossref
(requêtes « Mali », « autosomal STR », « allele frequency », « forensic »). Elle n'a pas
permis d'identifier de table de fréquences autosomal STR publiée pour le Mali.

Les données ouest-africaines disponibles concernent surtout :

| Pays | Référence | Loci | Statut |
|---|---|---|---|
| Burkina Faso | Zeye et al. 2024, *Sci Rep* 14: 7369 | 20 | ouvert, table supplémentaire exploitable |
| Ghana | étude 2023 | 15 | publication |
| Sierra Leone | étude 2021 | 18 | publication |
| Nigeria | études de population | variable | publications |

Le Burkina Faso est le pays limitrophe dont la base publiée est la plus complète et la
plus proche géographiquement et démographiquement du Mali (populations mandé, gur,
sahéliennes, flux migratoires anciens). C'est la référence retenue.

## 2. Source utilisée

- **Zeye M.M.J., Ouedraogo S.Y., Bado P., Zoure A.A., Djigma F.W., Wu X., Simporé J.**
  *Forensic autosomal and gonosomal short tandem repeat marker reference database for
  populations in Burkina Faso.* Scientific Reports, 2024, 14: 7369.
  <https://doi.org/10.1038/s41598-024-58179-4>
- **396 individus non apparentés**, 20 loci STR autosomal (kit MICROREADER 21 ID System).
- Fichier intégré : `data/BurkinaFaso_WestAfrica_2024.txt` (fréquences arrondies à 10⁻⁶,
  somme contrôlée à 1 par locus).

### Loci communs avec CELL-ID AI

17 loci sur 20 sont disponibles :

`D3S1358, vWA, FGA, D8S1179, D21S11, D18S51, D5S818, D13S317, D7S820, CSF1PO, TPOX,
TH01, D16S539, D2S1338, D19S433, D12S391, D2S441`

Trois loci du référentiel CELL-ID AI sont absents de la publication :

`D1S1656, D10S1248, D22S1045`

Ils sont **exclus du calcul**, marqués « sans donnée » dans le rapport, et ne sont
**jamais imputés** par une fréquence plancher. Le nombre de loci réellement comparés est
donc au maximum de 17 (au lieu de 20), ce qui est affiché dans chaque analyse.

## 3. Ce que cela change dans les calculs

- La population « Mali / Afrique de l'Ouest (Burkina Faso 2024) » est la référence par
  défaut de l'application de bureau et de la PWA.
- Le rapport de vraisemblance est calculé avec les fréquences ouest-africaines pour les
  17 loci disponibles. Il n'est pas « corrigé » pour le Mali : c'est une approximation
  régionale assumée.
- Un LR calculé avec cette table n'a pas la même valeur qu'avec une table européenne.
  Il ne faut donc pas comparer directement des LR produits avec des populations
  différentes sans le signaler.
- La probabilité a posteriori affichée suppose une hypothèse préalable de 50/50 et une
  seule alternative « même personne / personne différente ». Ce n'est pas une probabilité
  de culpabilité.

## 4. Sous-structure et endogamie : le point critique

Le Mali compte une vingtaine de groupes linguistiques et culturels (bambara, peul,
soninké, songhaï, dogon, tamasheq, malinké, sénoufo, bobo, etc.). Le degré d'endogamie
varie fortement selon les régions, les familles et les générations. Une table unique,
_a fortiori_ celle d'un pays voisin, ne représente pas cette diversité.

La correction de sous-structure de Balding–Nichols (θ) atténue le biais :

| θ | Usage | Remarque |
|---|---|---|
| 0,01 | valeur par défaut | usage général, populations supposées peu structurées |
| 0,02 | population endogame | à essayer pour les groupes fortement apparentés |
| 0,03 | forte endogamie | scénario de sensibilité, pas une valeur « vraie » |

**Recommandation** : rejouer l'analyse avec θ = 0,02 et θ = 0,03. Si le verdict change,
le dossier est sensible à la structure de population : le signaler explicitement et
éviter toute conclusion forte. L'application de bureau/PWA permet de choisir θ ; le
serveur FastAPI utilise θ = 0,01 par défaut.

## 5. Usages réalistes au Mali

- **Formation** : OPJ, magistrats, greffiers, étudiants en biologie/médecine légale.
  Comprendre ce qu'un LR dit et ne dit pas, repérer les anomalies (allèles manquants,
  mélanges, divergences).
- **Contrôle de cohérence** entre deux prélèvements d'une même personne (identité,
  doublon, inversion d'étiquettes) avant tout envoi à un laboratoire.
- **Appui indicatif** au regroupement familial ou à l'identification de mineurs, jamais
  comme preuve suffisante.
- **Préparation de dossiers** de disparition, de catastrophe ou de migration, en amont
  d'une analyse par un laboratoire accrédité.
- **Sensibilisation** à la chaîne de conservation et à la qualité des profils.

## 6. Contraintes de terrain

- **Chaleur** : 40–45 °C à Kayes, Gao ou Tombouctou. Privilégier les cartes FTA ou des
  écouvillons séchés avec dessiccant plutôt qu'un transport à +4 °C incertain.
- **Logistique** : délais de transport vers Bamako, coupures d'électricité, envoi
  éventuel des échantillons à un laboratoire étranger, formalités d'export.
- **Consentement** : expliquer en bambara, peul, songhaï ou tamasheq avec un interprète
  formé ; tracer le consentement et le droit de retrait.
- **Confidentialité** : pseudonymiser dès le prélèvement. Ne jamais saisir de nom, de
  numéro de dossier réel ou de données de santé dans cet outil de démonstration.
- **Traçabilité** : documenter qui prélève, quand, où, sur quel support, et comment
  l'échantillon est conservé jusqu'à l'analyse.

## 7. Cadre institutionnel et juridique

À notre connaissance, le Mali ne dispose pas d'un laboratoire de génétique forensique
accrédité réalisant en routine les analyses ADN judiciaires ; les prélèvements seraient
adressés à des laboratoires étrangers. **Cette situation doit être vérifiée auprès des
autorités compétentes avant tout usage réel.**

Points de vigilance :

- la preuve scientifique est appréciée par le juge ; un logiciel ne remplace ni un
  laboratoire accrédité, ni une expertise contradictoire ;
- protection des données : loi n° 2013-015 du 21 mai 2013 relative à la protection des
  données à caractère personnel (à vérifier dans sa version en vigueur) ;
- principes : nécessité, proportionnalité, consentement, intérêt supérieur de l'enfant,
  droit d'accès et de rectification ;
- toute analyse réelle exige un cadre habilitant, une chaîne de conservation documentée
  et une lecture critique par un expert.

## 8. Limites scientifiques

- Pas de déconvolution de mélanges, pas de stutter, pas de seuils analytiques de
  laboratoire.
- Pas de LR de parenté dédié : le verdict « lien de parenté possible » est indicatif.
- Le module IA est expérimental et entraîné sur des données européennes ; sur la
  référence ouest-africaine, sa sortie est encore plus indicative.
- Les fréquences dépendent de la population ; le LR n'est pas une probabilité de
  culpabilité.
- La table source est burkinabè : elle ne remplace pas une future table malienne.

## 9. Maintenance : quand une table malienne paraîtra

1. Déposer le fichier au format `locus` puis `allèle<TAB>fréquence` dans `data/`.
2. Ajouter la population dans `app/services/seed.py` (`POPULATIONS`).
3. Relancer `scripts/export_pwa.py` puis les tests (`pytest`).
4. Mettre à jour cette note, `docs/APPLICATION.md` et la page « Réalités du Mali ».
5. Incrémenter le cache du service worker (`docs/app/sw.js`) et la version.

## 10. Citation

> Zeye M.M.J. et al. (2024). Forensic autosomal and gonosomal short tandem repeat marker
> reference database for populations in Burkina Faso. *Scientific Reports* 14: 7369.
> <https://doi.org/10.1038/s41598-024-58179-4>

Fréquences norSTR (Europe, Norvège) : package `norSTR` de Magnus Dehli Vigeland (CRAN),
licence GPL-3 ; citation obligatoire.

Code CELL-ID AI : licence MIT.
