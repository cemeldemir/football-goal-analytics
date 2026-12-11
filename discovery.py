"""FGA-004. No provider values cross the reporting boundary."""
import argparse
import json
import math
import os
import re
import time
from http.client import HTTPSConnection
from urllib.parse import urlencode

TARGETS = [
    ("GB ENG GB-ENG GBENG EN", "Premier League"),
    ("GB ENG GB-ENG GBENG EN", "Championship"),
    ("DE DEU GER", "Bundesliga"), ("DE DEU GER", "2. Bundesliga"),
    ("ES ESP", "La Liga|LaLiga"), ("ES ESP", "Segunda División|LaLiga2"),
    ("FR FRA", "Ligue 1"), ("FR FRA", "Ligue 2"),
    ("IT ITA", "Serie A"), ("IT ITA", "Serie B"),
    ("NL NLD NED", "Eredivisie"), ("BE BEL", "First Division A|Pro League"),
    ("PT PRT POR", "Liga Portugal|Primeira Liga"),
    ("TR TUR", "Süper Lig|Super Lig"), ("DK DNK DEN", "Superligaen|Superliga"),
    ("NO NOR", "Eliteserien"), ("AT AUT", "Bundesliga"),
    ("CH CHE SUI", "Super League"), ("PL POL", "Ekstraklasa"),
    ("CZ CZE", "1. Liga|1. liga|First League"),
]


class Stop(Exception):
    pass


class Client:
    def __init__(self, cap):
        self.left = cap

    def get(self, path):
        if self.left <= 0:
            raise Stop
        self.left -= 1
        time.sleep(.25)
        conn = HTTPSConnection("api.pitchapi.dev", timeout=12)
        try:
            conn.request("GET", "/v1/" + path,
                         headers={"X-API-KEY": os.environ["PITCH_API_KEY"]})
            response = conn.getresponse()
            if response.status not in (200, 403, 404):
                print("HTTP", response.status)
                raise Stop
            if response.getheader("Link") or int(response.getheader("X-Quota-Remaining", "100")) < 10:
                raise Stop
            payload = json.loads(response.read(4_000_000))
            if response.status == 403:
                if payload.get("error", {}).get("code") == "PLAN_UPGRADE_REQUIRED":
                    return None
                raise Stop
            if response.status == 404:
                return None
            return payload
        finally:
            conn.close()


def pages(get, path, field, expected=None):
    rows = []
    for page in range(1, 5):
        suffix = ("&" if "?" in path else "?") + f"page={page}"
        obj = get(path if page == 1 else path + suffix)
        if obj is None and page == 1:
            return None
        data = obj["data"]
        if expected and (data["league"]["id"], data["league"]["season"]) != expected:
            raise Stop
        if not isinstance(data[field], list):
            raise Stop
        rows.extend(data[field])
        meta = obj.get("pagination", data.get("pagination"))
        if meta is None:
            if any(k in part for part in (obj, data) for k in ("next", "next_page", "cursor", "has_more")):
                raise Stop
            return rows
        if meta["page"] != page or meta["total_pages"] < page:
            raise Stop
        if page == meta["total_pages"]:
            return rows
    raise Stop


def valid_id(value):
    return isinstance(value, str) and bool(re.fullmatch(r"[A-Za-z0-9_-]{1,80}", value))


def resolve(rows, target):
    codes, names = target
    hits = [r for r in rows if r["country_code"].upper() in codes.split()
            and r["name"] in names.split("|")]
    if len(hits) == 1 and valid_id(hits[0]["id"]):
        return hits[0]
    return None


def numeric(value, integer=False):
    if type(value) not in (int, float, str):
        return False
    return bool(re.fullmatch(r"[0-9]+" if integer else r"[0-9]+(?:\.[0-9]+)?",
                             str(value))) and math.isfinite(float(value))


def metrics(data, mid):
    if data["match_id"] != mid:
        raise Stop
    periods = [p for p in data["periods"] if p["period"].lower() in
               ("all", "full", "fulltime", "full_time", "match", "full match")]
    if len(periods) != 1:
        return [0]*4
    items = [i for g in periods[0]["groups"] for i in g["items"]]
    keys = {i["key"] for i in items if re.fullmatch(
        r"(?i)[a-z_]*(?:shot|goal|xg|target)[a-z_]*", i["key"])}
    print("FIELDS", *sorted(keys))
    print("SCHEMA", len(items), sum(numeric(i.get("home")) for i in items))
    counts = [1]
    for index, labels in enumerate((("expectedgoals", "expectedgoalsxg", "xg"),
                                    ("totalshots", "shots", "shotstotal"),
                                    ("shotsontarget", "shotsongoal"))):
        found = [i for i in items if any(re.sub("[^a-z]", "", i[k].lower()) in labels
                                        for k in ("key", "title"))]
        print("SCHEMA", index, len(found), sum(numeric(i.get("home")) for i in found))
        counts.append(int(len(found) == 1 and all(
            numeric(found[0].get(side), index > 0) for side in ("home", "away"))))
    return counts


def probe(get, league, season):
    lid = league["id"]
    path = f"leagues/{lid}/matches?" + urlencode(dict(season=season, status="played"))
    rows = pages(get, path, "matches", (lid, season))
    if rows is None:
        return [-1]
    done = [r for r in rows if r.get("status") == "finished"]
    ids = [r.get("id") for r in done if valid_id(r.get("id"))]
    sample = sorted((r for r in done if valid_id(r.get("id")) and ids.count(r["id"]) == 1),
                    key=lambda r: r["id"])[:2]
    scores = sum(all(type(r.get(k)) is int and r[k] >= 0 for k in ("score_home", "score_away"))
                 for r in sample)
    totals = [0]*5
    for row in sample:
        mid = row["id"]
        obj = get(f"matches/{mid}/stats")
        if obj:
            totals = [a+b for a,b in zip(totals, [1]+metrics(obj["data"], mid))]
    return [len(rows), len(done), len(ids), len(set(ids)), len(sample), scores, *totals]


def discover(get):
    rows = pages(get, "leagues", "leagues")
    mapped = [resolve(rows, target) for target in TARGETS]
    if len({r["id"] for r in mapped if r}) != sum(map(bool, mapped)):
        raise Stop
    print("MAPPED", sum(map(bool, mapped)), len(TARGETS), len(rows), flush=True)
    for index, league in enumerate(mapped[:1], 1):
        if not league:
            print("UNRESOLVED", index)
            continue
        for offset in range(1):
            start = 2026 - offset
            season = str(start) if index == 16 else f"{start}/{start+1}"
            result = probe(get, league, season)
            print("COUNT", index, offset, int(season in league["seasons"]), *result, flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--cap", type=int, choices=range(1, 182), default=181)
    args = parser.parse_args()
    client = Client(args.cap)
    try:
        if (os.getenv("GITHUB_REPOSITORY"), os.getenv("GITHUB_REF"), os.getenv("GITHUB_EVENT_NAME")) != (
                "cemeldemir/football-goal-analytics", "refs/heads/research/fga-004", "push"):
            raise Stop
        discover(client.get)
    except Exception:
        raise SystemExit("Discovery stopped. Remaining cells untested.") from None
    finally:
        print("REQUESTS", args.cap-client.left)
