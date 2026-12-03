# Tutoriel de l'API REST Moodle

Ce guide présente les appels REST de Moodle et quelques fonctions courantes. La liste ci-dessous est indicative : les fonctions réellement utilisables dépendent de la version de Moodle, du service externe associé au jeton et des permissions du compte.

## Configuration

L'URL REST utilisée par le projet est :

```text
https://learning.esiea.fr/webservice/rest/server.php
```

Le jeton est lu depuis `moodle_token.txt`, fichier exclu de Git par `.gitignore`. Utilisez un jeton valide et ne le publiez jamais.

```python
from pathlib import Path

import requests

URL = "https://learning.esiea.fr/webservice/rest/server.php"
TOKEN = Path(__file__).with_name("moodle_token.txt").read_text(
    encoding="utf-8"
).strip()

if not TOKEN or TOKEN == "PASTE_NEW_MOODLE_TOKEN_HERE":
    raise ValueError("Renseignez un jeton Moodle valide dans moodle_token.txt.")


def moodle_request(function, **arguments):
    params = {
        "wstoken": TOKEN,
        "wsfunction": function,
        "moodlewsrestformat": "json",
        **arguments,
    }
    response = requests.get(URL, params=params, timeout=30)
    response.raise_for_status()
    result = response.json()

    # Moodle peut renvoyer une erreur dans le JSON, même si HTTP a réussi.
    if isinstance(result, dict) and "exception" in result:
        raise RuntimeError(
            f"Erreur Moodle {result.get('errorcode')}: {result.get('message')}"
        )
    return result
```

## Obtenir la liste autorisée pour le jeton

La fonction `core_webservice_get_site_info` renvoie les informations du compte connecté et, lorsque l'appel utilise un jeton de service valide, la liste des fonctions associées à ce service.

```python
site_info = moodle_request("core_webservice_get_site_info")

for function in site_info.get("functions", []):
    print(function["name"])
```

Si cette fonction n'est pas autorisée ou si la liste est vide, demandez à un administrateur Moodle de consulter **Administration du site → Serveur → Services web → Documentation de l'API** et de vérifier les fonctions rattachées au service du jeton.

## Fonctions Moodle courantes

Les noms suivants sont des exemples de fonctions Moodle standards. Leur présence dans cette liste ne garantit pas qu'elles soient activées pour votre jeton.

| Domaine | Fonction exemple | Utilité générale |
|---|---|---|
| Inscriptions | `core_enrol_get_users_courses` | Obtenir les cours d'un utilisateur. |
| Cours | `core_course_get_courses` | Obtenir des informations sur les cours accessibles. |
| Utilisateurs | `core_user_get_users_by_field` | Rechercher des utilisateurs à partir d'un champ autorisé. |
| Devoirs | `mod_assign_get_assignments` | Consulter les devoirs de cours. |
| Quiz | `mod_quiz_get_quizzes_by_courses` | Consulter les quiz de cours. |
| Notes | `gradereport_user_get_grade_items` | Obtenir des éléments du rapport de notes. |
| Calendrier | `core_calendar_get_calendar_events` | Consulter des événements du calendrier. |

Les paramètres requis et les données renvoyées varient selon la fonction et la version de Moodle. Consultez la documentation de l'API de votre site pour connaître les signatures exactes.

## Exemple : récupérer les cours d'un utilisateur

Le script `GetCourses.py` appelle `core_enrol_get_users_courses`. Remplacez l'identifiant par celui de l'utilisateur concerné si votre compte a les permissions nécessaires.

```python
user_id = 12345
courses = moodle_request(
    "core_enrol_get_users_courses",
    userid=user_id,
)

for course in courses:
    print(course["id"], course["fullname"])
```

## Récupérer les notes visibles d'un utilisateur

La fonction `gradereport_user_get_grade_items` prend un identifiant de cours et un identifiant utilisateur. Pour consulter les notes de l'utilisateur associé au jeton, récupérez son `userid` avec `core_webservice_get_site_info`, puis appelez la fonction pour chaque cours. Les champs `graderaw` et `gradeformatted` peuvent être absents si aucune note n'a été saisie.

```python
site_info = moodle_request("core_webservice_get_site_info")
user_id = site_info["userid"]
courses = moodle_request(
    "core_enrol_get_users_courses",
    userid=user_id,
)

for course in courses:
    result = moodle_request(
        "gradereport_user_get_grade_items",
        courseid=course["id"],
        userid=user_id,
    )
    for user_grades in result["usergrades"]:
        for item in user_grades["gradeitems"]:
            if item.get("gradeishidden") or item.get("gradehiddenbydate"):
                continue
            if item.get("graderaw") is not None:
                print(
                    course["fullname"],
                    item["itemname"],
                    item.get("gradeformatted", item["graderaw"]),
                )
```

Cette fonction doit être autorisée pour le jeton. L'utilisateur doit aussi avoir le droit de consulter ses notes dans chaque cours. Les notes masquées ne sont pas affichées.

## Erreurs fréquentes

- **Fonction non autorisée** : elle n'est pas incluse dans le service associé au jeton.
- **Permissions insuffisantes** : le compte lié au jeton n'a pas la capacité Moodle nécessaire.
- **Paramètre invalide ou manquant** : vérifiez la signature de la fonction dans la documentation de l'API du site.
- **Erreur d'authentification** : vérifiez que le jeton est valide, non expiré et autorisé pour le protocole REST.

## Références

- [Documentation développeur Moodle : services externes](https://moodledev.io/docs/apis/subsystems/external)
- [Référence Moodle : fonctions de services web](https://docs.moodle.org/dev/Web_service_API_functions)
