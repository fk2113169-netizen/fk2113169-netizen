"""Fetches the public activity numbers. Keeps the last good ones if GitHub doesn't answer."""
import json, subprocess
from common import DATA, OWNER

FILE = DATA / "activity.json"
QUERY = ('{user(login:"%s"){repositories(privacy:PUBLIC,ownerAffiliations:OWNER){totalCount} contributionsCollection{contributionCalendar'
         '{weeks{contributionDays{date contributionCount}}}}}}' % OWNER)


def activity(fresh=True):
    if fresh:
        try:
            out = subprocess.run(["gh", "api", "graphql", "-f", "query=" + QUERY], check=True, capture_output=True, timeout=30).stdout
            user = json.loads(out)["data"]["user"]
            weeks = user["contributionsCollection"]["contributionCalendar"]["weeks"]
            new = {"repos": user["repositories"]["totalCount"],
                   "weeks": [[w["contributionDays"][0]["date"], sum(d["contributionCount"] for d in w["contributionDays"])] for w in weeks]}
            if sum(w[1] for w in new["weeks"]):
                FILE.write_text(json.dumps(new, separators=(",", ":")), encoding="utf8", newline="\n")
        except (subprocess.SubprocessError, OSError, KeyError, TypeError, ValueError) as e:
            print("kept the old activity numbers:", type(e).__name__)
    return json.loads(FILE.read_text(encoding="utf8"))
