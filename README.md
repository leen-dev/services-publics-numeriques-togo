# Services publics numériques au Togo : adoption et performance

Cas d'étude Data Analyst, Togo AI Lab (échéance : 16 décembre 2026).
Les données sont synthétiques. Elles ne sont pas des statistiques officielles.

## Contenu du dépôt

| Élément | Rôle |
|---|---|
| `01_audit_eda_nettoyage.ipynb` | Audit, EDA, nettoyage, journal, export des données propres |
| `02_kpi_analyses.ipynb` | 10 KPI, fiches KPI, réponses aux 6 questions de décision |
| `app.py` | Tableau de bord Streamlit (5 vues) |
| `data_clean/` | Données propres produites par le notebook 01 |
| `docs/` | Journal des transformations, dictionnaire des données propres, fiches KPI, tableau des KPI, schéma du modèle, graphiques |
| `Presentation_Togo_AI_Lab.pptx` | Restitution (7 diapositives, un titre, une annexe) |
| `requirements.txt` | Dépendances |

Les 8 fichiers bruts (`datasets/`) ne sont pas dans le dépôt : l'énoncé en réserve l'usage au cas d'étude.
Ils restent intacts. Les notebooks ne les modifient jamais.

## Prérequis

- Python 3.11 ou plus récent (testé avec Python 3.12).
- Versions testées : pandas 3.0, numpy 2.5, matplotlib 3.11, streamlit 1.68.
- Les versions minimales sont dans `requirements.txt`.

## Reproduire les résultats

1. Installer les dépendances : `pip install -r requirements.txt`
2. Placer les 8 CSV bruts dans un dossier `datasets/`, à côté des notebooks (séparateur `;`, encodage UTF-8 avec BOM).
3. Exécuter `01_audit_eda_nettoyage.ipynb` en entier. Il crée `data_clean/` et `docs/journal_transformations.csv`.
4. Exécuter `02_kpi_analyses.ipynb` en entier. Il crée `docs/tableau_kpi.csv`, `docs/fiches_kpi.csv` et les graphiques.
5. Lancer le tableau de bord : `streamlit run app.py`

## Choix méthodologiques principaux

- Valeurs impossibles (délais négatifs, scores hors échelle 1 à 5, portée négative) : mises à vide, jamais imputées.
- Lignes douteuses (paiement sur transaction non terminée, date avant le lancement du service) : conservées avec un drapeau.
- Jointures contrôlées avant usage. La commune d'une structure ne correspond à celle de la transaction que dans 0,9 % des cas : le territoire vient de la commune de la transaction.
- Un `usager_id` apparaît dans plusieurs communes : aucun indicateur par usager.
- Tickets, enquête et campagnes n'ont pas de clé vers les transactions : comparaisons par service, commune, région ou période.
- Les taux sont calculés à partir des composantes brutes (somme sur somme).
- Décembre 2026 (1 seul jour de données) est exclu des tendances.

## Limites

Données fictives. Associations, pas causes. Une seule année de mesure de connectivité par commune.
Écarts souvent faibles : le hasard est possible. Détail dans les notebooks et les fiches KPI.
