# MoodleTest

Petit script Python qui interroge l'API REST de Moodle pour récupérer les cours d'un utilisateur avec la fonction `core_enrol_get_users_courses`.

## Prérequis

- Python 3 installé
- Un jeton Moodle autorisé à utiliser l'API REST et la fonction demandée

## Installation sous Windows

Depuis le dossier du projet, créez et activez un environnement virtuel, puis installez les dépendances :

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

## Configurer le jeton

Ouvrez `moodle_token.txt` et remplacez son contenu par un jeton Moodle valide. Ce fichier est ignoré par Git. Ne publiez jamais votre jeton; si un jeton a été exposé, révoquez-le et utilisez-en un nouveau.

## Lancer le script

```powershell
python .\GetCourses.py
```

Le script affiche l'identifiant et le nom des cours retournés par Moodle. L'identifiant utilisateur envoyé à l'API est défini dans `GetCourses.py` (`userid`); adaptez-le si nécessaire et si votre compte a les permissions requises.

## Documentation API

Consultez [APItutoriel.md](APItutoriel.md) pour les exemples d'appels REST et les indications permettant de découvrir les fonctions autorisées pour votre jeton.

Les fonctions disponibles dépendent de la configuration du service web Moodle et des permissions associées au compte.
