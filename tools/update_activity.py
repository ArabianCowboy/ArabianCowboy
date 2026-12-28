#!/usr/bin/env python3
"""Daily job: fetch the public contribution calendar and redraw the banner matrix.

Reads GH_TOKEN (the workflow's own token is enough) and LOGIN.
Writes data/activity.json and updates assets/hero.svg in place.
Fails loudly instead of writing a wrong picture.
"""
import json
import os
import sys
import urllib.request

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import matrix  # noqa: E402

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
QUERY = """query($login:String!){user(login:$login){contributionsCollection{contributionCalendar{
weeks{contributionDays{date contributionCount}}}}}}"""


def fetch(login, token):
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": QUERY, "variables": {"login": login}}).encode(),
        headers={"Authorization": f"bearer {token}", "Content-Type": "application/json", "User-Agent": "profile-activity"})
    with urllib.request.urlopen(req, timeout=30) as r:
        body = json.load(r)
    if body.get("errors") or not (body.get("data") or {}).get("user"):
        raise SystemExit(f"GitHub API did not return a calendar: {body.get('errors') or body}")
    weeks = body["data"]["user"]["contributionsCollection"]["contributionCalendar"]["weeks"]
    days = [d for w in weeks for d in w["contributionDays"]]
    if len(days) < matrix.DAYS:
        raise SystemExit(f"expected at least {matrix.DAYS} days, got {len(days)}")
    return days[-matrix.DAYS:]


def main():
    token = os.environ.get("GH_TOKEN") or os.environ.get("GITHUB_TOKEN")
    login = os.environ.get("LOGIN") or os.environ.get("GITHUB_REPOSITORY_OWNER")
    if not token or not login:
        raise SystemExit("GH_TOKEN and LOGIN are required")
    days = fetch(login, token)
    os.makedirs(os.path.join(ROOT, "data"), exist_ok=True)
    with open(os.path.join(ROOT, "data", "activity.json"), "w") as f:
        json.dump({"from": days[0]["date"], "to": days[-1]["date"],
                   "counts": [d["contributionCount"] for d in days]}, f)
        f.write("\n")
    path = os.path.join(ROOT, "assets", "hero.svg")
    with open(path, encoding="utf-8") as f:
        svg = f.read()
    with open(path, "w", encoding="utf-8") as f:
        f.write(matrix.splice(svg, matrix.render([d["contributionCount"] for d in days])))
    print(f"matrix redrawn for {days[0]['date']} to {days[-1]['date']}, {sum(d['contributionCount'] for d in days)} contributions")


if __name__ == "__main__":
    main()
