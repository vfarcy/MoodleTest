from pathlib import Path

import requests

TOKEN_FILE = Path(__file__).with_name("moodle_token.txt")
TOKEN = TOKEN_FILE.read_text(encoding="utf-8").strip()
if not TOKEN:
    raise ValueError(f"{TOKEN_FILE.name} is empty. Add a newly generated Moodle token.")

URL = "https://learning.esiea.fr/webservice/rest/server.php"

params = {
    "wstoken": TOKEN,
    "wsfunction": "core_enrol_get_users_courses",
    "userid": 11261,
    "moodlewsrestformat": "json"
}

courses = requests.get(URL, params=params).json()

for c in courses:
    print(c["id"], c["fullname"])
