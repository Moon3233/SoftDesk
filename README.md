# SoftDesk Support — API RESTful

API de suivi de problèmes (projets, contributeurs, issues, commentaires) développée avec **Django** et **Django REST Framework**, dans le cadre du projet OpenClassrooms SoftDesk.

## Prérequis

- Python 3.12+
- [Pipenv](https://pipenv.pypa.io/) (recommandé par le cahier des charges) ou `venv` + `pip`

## Installation

### Option A — Pipenv

```bash
cd SoftDesk
pipenv install
pipenv shell
python manage.py migrate
```

### Option B — venv classique

**Linux / macOS**

```bash
cd SoftDesk
python3 -m venv venv
source venv/bin/activate
pip install django djangorestframework djangorestframework-simplejwt drf-nested-routers
python manage.py migrate
```

**Windows (CMD ou PowerShell)**

```cmd
cd SoftDesk
python -m venv venv
venv\Scripts\activate
pip install django djangorestframework djangorestframework-simplejwt drf-nested-routers
python manage.py migrate
```

> Sous PowerShell, si l'activation est bloquée : `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned`, puis relancez `venv\Scripts\activate`.

## Lancer le serveur

```bash
python manage.py runserver 8001
```

L'API est accessible sur : **http://127.0.0.1:8001/**

Interface navigable DRF (liste des routes) : http://127.0.0.1:8001/

> Si le port 8001 est libre, vous pouvez utiliser `8000` — pensez alors à mettre à jour `base_url` dans l'environnement Postman.

## Créer un superutilisateur (admin Django)

Utile pour accéder à l'interface d'administration (`/admin/`) et gérer les données en base.

```bash
python manage.py createsuperuser
```

La commande demande un **nom d'utilisateur**, un **mot de passe** et un **âge** (minimum 15 ans).

En mode non interactif :

```bash
DJANGO_SUPERUSER_PASSWORD="votre_mot_de_passe" python manage.py createsuperuser --noinput --username admin --age 25
```

Une fois le compte créé, connectez-vous sur : **http://127.0.0.1:8001/admin/**

## Authentification

1. **Inscription** — `POST /signup/` (sans token)
2. **Connexion** — `POST /login/` → récupère un JWT (`access` + `refresh`)
3. **Requêtes suivantes** — en-tête :

```
Authorization: Bearer <votre_token_access>
```

Exemple d'inscription :

```json
{
  "username": "alice",
  "password": "password123",
  "first_name": "Alice",
  "last_name": "Martin",
  "age": 25,
  "phone": "0600000001",
  "can_be_contacted": true,
  "can_data_be_shared": false
}
```

## Endpoints

| Méthode | URL | Description |
|---------|-----|-------------|
| POST | `/signup/` | Inscription |
| POST | `/login/` | Connexion JWT |
| GET | `/users/me/` | Consulter son profil (RGPD) |
| PATCH | `/users/me/` | Modifier son profil (RGPD) |
| DELETE | `/users/me/` | Supprimer son compte (droit à l'oubli) |
| GET | `/projects/` | Lister ses projets (paginé) |
| POST | `/projects/` | Créer un projet |
| GET | `/projects/{id}/` | Détail d'un projet |
| PUT/PATCH | `/projects/{id}/` | Modifier un projet (auteur uniquement) |
| DELETE | `/projects/{id}/` | Supprimer un projet (auteur uniquement) |
| GET | `/projects/{id}/users/` | Lister les contributeurs |
| POST | `/projects/{id}/users/` | Ajouter un contributeur (`{"user": 2}`) |
| DELETE | `/projects/{id}/users/{user_id}/` | Retirer un contributeur |
| GET | `/projects/{id}/issues/` | Lister les issues (paginé) |
| POST | `/projects/{id}/issues/` | Créer une issue |
| GET | `/projects/{id}/issues/{id}/` | Détail d'une issue |
| PUT/PATCH | `/projects/{id}/issues/{id}/` | Modifier (auteur uniquement) |
| DELETE | `/projects/{id}/issues/{id}/` | Supprimer (auteur uniquement) |
| GET | `/projects/{id}/issues/{id}/comments/` | Lister les commentaires (paginé) |
| POST | `/projects/{id}/issues/{id}/comments/` | Créer un commentaire |
| GET | `/projects/{id}/issues/{id}/comments/{uuid}/` | Détail |
| PUT/PATCH | `/projects/{id}/issues/{id}/comments/{uuid}/` | Modifier (auteur uniquement) |
| DELETE | `/projects/{id}/issues/{id}/comments/{uuid}/` | Supprimer (auteur uniquement) |

## Tester avec Postman

1. Importer dans Postman :
   - `postman/SoftDesk_API.postman_collection.json`
   - `postman/SoftDesk_Local.postman_environment.json`
2. Sélectionner l'environnement **SoftDesk - Local**
3. Ajuster `base_url` si besoin (défaut : `http://127.0.0.1:8001`)
4. Lancer la collection **Run collection** (dossiers 01 → 07 dans l'ordre)

Pour un run complet sur une base vierge :

```bash
python manage.py flush --no-input
python manage.py migrate
```

## Audit des dépendances (OWASP)

Vérifier les vulnérabilités des bibliothèques :

```bash
pip install pip-audit
pip-audit
```

## Structure du projet

```
SoftDesk/
├── api/                 # Application principale (modèles, vues, permissions)
├── softdesk/            # Configuration Django
├── postman/             # Collection Postman
├── manage.py
├── Pipfile
└── db.sqlite3           # Base SQLite (développement)
```

## Conformité au cahier des charges

### Conception — modèles et métier

| Exigence | Statut |
|----------|--------|
| Modèles `User`, `Contributor`, `Project`, `Issue`, `Comment` | ✅ |
| User : âge, `can_be_contacted`, `can_data_be_shared` | ✅ |
| Vérification âge ≥ 15 ans à l'inscription | ✅ |
| Authentification JWT (`username` + `password`) | ✅ |
| Types de projet : Back-end, Front-end, iOS, Android | ✅ |
| Créateur = auteur + contributeur automatique | ✅ |
| Accès projet/issues/comments réservé aux contributeurs | ✅ |
| Issue : priorité LOW / MEDIUM / HIGH | ✅ |
| Issue : tag BUG / FEATURE / TASK | ✅ |
| Issue : statut To Do / In Progress / Finished (défaut To Do) | ✅ |
| Assignation à un contributeur du projet uniquement | ✅ |
| Commentaire avec UUID auto-généré | ✅ |
| Horodatage `created_time` sur les ressources | ✅ |
| Seul l'auteur peut modifier/supprimer (lecture pour les autres) | ✅ |
| Pagination des listes | ✅ |
| Tests via collection Postman | ✅ |

### Exigences sécurité & optimisation

| Exigence | Statut |
|----------|--------|
| JWT via `djangorestframework-simplejwt` | ✅ |
| Authentification obligatoire par défaut (DRF) | ✅ |
| Permissions basées sur l'auteur des ressources | ✅ |
| Accès projet limité aux contributeurs | ✅ |
| Issues/comments visibles par les contributeurs, modifiables par l'auteur | ✅ |
| RGPD : accès et rectification du profil | ✅ |
| RGPD : droit à l'oubli (`DELETE /users/me/`) | ✅ |
| RGPD : consentement contact / partage des données | ✅ |
| RGPD : vérification de l'âge | ✅ |
| Green code : pagination | ✅ |
| Green code : requêtes optimisées (`select_related`) | ✅ |
| Gestion des dépendances via Pipfile | ✅ |
| Audit `pip-audit` / Safety | ⚠️ À lancer manuellement (voir ci-dessus) |

## Technologies

- Django 5+
- Django REST Framework
- djangorestframework-simplejwt
- drf-nested-routers
- SQLite (développement)
