# Atelier DevOps et CI/CD — réservation de salle

Application de réservation de salle pour l'exposé **DevOps : intégration et livraison continues** (Génie logiciel, SupMTI Meknès). Une salle accepte au plus 8 personnes. Chaque modification est vérifiée par un pipeline GitHub Actions. Un push sur `main` dont toutes les étapes réussissent publie une page sur GitHub Pages.

![CI/CD](https://github.com/I1EA/devops-cicd-atelier/actions/workflows/ci.yml/badge.svg)

**Site publié :** [https://i1ea.github.io/devops-cicd-atelier/](https://i1ea.github.io/devops-cicd-atelier/)

La source Pages du dépôt doit être **GitHub Actions** (Settings → Pages → Build and deployment). Le jeton du workflow ne peut pas activer ce réglage. Tant qu'il manque, l'étape Déploiement s'arrête (« Get Pages site failed ») et l'adresse ci-dessus ne répond pas encore.

## Application

| Fichier | Rôle |
| --- | --- |
| `reservation.py` | Règle de capacité (`CAPACITE_MAX`, `peut_reserver`, `reserver`) et version |
| `tests/` | Tests pytest de cette règle |
| `requirements.txt` | Dépendance de test (`pytest`) |
| `Dockerfile` | Recette de l'image Docker |
| `.github/workflows/ci.yml` | Pipeline CI/CD |

Les tests se lancent en local ainsi :

```bash
pip install -r requirements.txt
pytest
```

L'image se construit ainsi :

```bash
docker build -t reservation-salle .
docker run --rm reservation-salle
```

## Déclenchement automatique

Le workflow **CI/CD** démarre sans intervention :

- à chaque **push**, quelle que soit la branche ;
- à chaque **pull request**.

Un échec interrompt la suite : les étapes suivantes ne s'exécutent pas. Les exécutions, vertes ou rouges, sont dans l'onglet [Actions](https://github.com/I1EA/devops-cicd-atelier/actions).

## Étapes

Les noms ci-dessous sont ceux affichés dans Actions.

| Étape | Rôle |
| --- | --- |
| **Build** | Vérifie la syntaxe Python (`py_compile`) de l'application et des tests. |
| **Tests** | Installe `pytest` et exécute la suite. |
| **Analyse** | Échoue si un mot de passe ou un secret est écrit en dur (`password`, `mot_de_passe`, `api_key`, `secret`) dans `reservation.py` ou `tests/`. |
| **Docker** | Construit l'image à partir du `Dockerfile`. |
| **Déploiement** | Génère une page statique (version, commit, date, résultats des tests) et la publie avec les actions officielles `configure-pages`, `upload-pages-artifact` et `deploy-pages`. Cette étape ne s'exécute qu'après un push sur `main`, une fois les quatre étapes précédentes au vert. |

## Page publiée

[https://i1ea.github.io/devops-cicd-atelier/](https://i1ea.github.io/devops-cicd-atelier/)

La page est régénérée à chaque déploiement réussi. Elle indique la version de l'application, le numéro de build, le commit, la date et le détail des tests. C'est l'adresse à ouvrir pendant la présentation : elle change après un push vert sur `main`.

## Démonstration rouge puis verte

`main` reste la branche déployée. Les essais volontaires passent par des pull requests.

- Une pull request retire le contrôle de capacité : l'étape **Tests** passe au rouge, et Docker comme Déploiement ne partent pas. Le correctif, poussé sur la même pull request, fait repasser le pipeline au vert. La pull request est ensuite fusionnée.
- Une autre pull request ajoute un secret en dur : l'étape **Analyse** bloque le pipeline. Cette pull request reste ouverte, comme exemple à ne pas fusionner.
