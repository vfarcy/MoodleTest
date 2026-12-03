import sys
from pathlib import Path

import requests

URL = "https://learning.esiea.fr/webservice/rest/server.php"
TOKEN_FILE = Path(__file__).with_name("moodle_token.txt")
TOKEN = TOKEN_FILE.read_text(encoding="utf-8").strip()

if not TOKEN or TOKEN == "PASTE_NEW_MOODLE_TOKEN_HERE":
    raise ValueError(f"Add a valid Moodle token to {TOKEN_FILE.name}.")


class MoodleAPIError(RuntimeError):
    pass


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

    if isinstance(result, dict) and "exception" in result:
        raise MoodleAPIError(
            f"{result.get('errorcode')}: {result.get('message')}"
        )
    return result


def main():
    site_info = moodle_request("core_webservice_get_site_info")
    user_id = site_info["userid"]
    courses = moodle_request(
        "core_enrol_get_users_courses",
        userid=user_id,
    )

    if not courses:
        print("Aucun cours trouvé pour ce compte Moodle.")
        return

    print(f"Notes visibles pour {site_info['fullname']}")
    inaccessible_courses = 0

    for course in courses:
        print(f"\n{course['fullname']} (ID {course['id']})")
        try:
            result = moodle_request(
                "gradereport_user_get_grade_items",
                courseid=course["id"],
                userid=user_id,
            )
        except MoodleAPIError as error:
            inaccessible_courses += 1
            print(f"  Impossible de récupérer les notes : {error}", file=sys.stderr)
            continue

        grade_count = 0
        hidden_count = 0

        for user_grades in result["usergrades"]:
            for item in user_grades["gradeitems"]:
                if item.get("gradeishidden") or item.get("gradehiddenbydate"):
                    hidden_count += 1
                    continue

                raw_grade = item.get("graderaw")
                if raw_grade is None:
                    continue

                formatted_grade = item.get("gradeformatted")
                if formatted_grade is None:
                    formatted_grade = str(raw_grade)

                print(f"  {item['itemname']}: {formatted_grade}")
                grade_count += 1

        if grade_count == 0:
            if hidden_count:
                print(f"  Aucune note visible ({hidden_count} note(s) masquée(s)).")
            else:
                print("  Aucune note enregistrée.")

        for warning in result.get("warnings", []):
            print(f"  Avertissement Moodle : {warning.get('message', warning)}")

    if inaccessible_courses:
        print(
            f"\nImpossible de consulter les notes de "
            f"{inaccessible_courses} cours avec les permissions actuelles.",
            file=sys.stderr,
        )


if __name__ == "__main__":
    main()
