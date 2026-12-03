# MoodleTest

Scripts Python pour interroger l'API REST Moodle : lister les cours d'un utilisateur et récupérer ses notes visibles.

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

## Lister les cours

```powershell
python .\GetCourses.py
```

Le script affiche l'identifiant et le nom des cours de l'utilisateur configuré dans `GetCourses.py`.

## Récupérer ses notes

```powershell
python .\GetGrades.py
```

Ce script utilise le compte associé au jeton pour parcourir ses cours et afficher les notes disponibles. Les notes masquées ou non encore enregistrées ne sont pas affichées. L'accès dépend des permissions Moodle et des fonctions autorisées pour le jeton.

## Documentation API

Consultez [APItutoriel.md](APItutoriel.md) pour les exemples d'appels REST et les indications permettant de découvrir les fonctions autorisées pour votre jeton.

Les fonctions disponibles dépendent de la configuration du service web Moodle et des permissions associées au compte.
