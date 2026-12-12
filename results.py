"""Normalize finished results in memory. Never log rows or response errors."""
from datetime import date, datetime, timezone
from discovery import TARGETS, pages, resolve, valid_id, urlencode, Stop

END = date(2026, 12, 11)


def normalize(row, league):
    if row.get("status") != "finished" or not valid_id(row.get("id")):
        return None
    try:
        kickoff = datetime.fromisoformat(row["time_utc"].replace("Z", "+00:00"))
        if kickoff.utcoffset() is None:
            return None
        utc = kickoff.astimezone(timezone.utc).date()
        if not 0 <= (END - utc).days < 7:
            return None
        teams = [row[k]["name"].strip() for k in ("home_team", "away_team")]
        scores = [row[k] for k in ("score_home", "score_away")]
        if not all(t and len(t) <= 150 and t.isprintable() for t in teams):
            return None
        if not all(type(n) is int and 0 <= n <= 999 for n in scores):
            return None
        return [utc.isoformat(), league, *teams, *scores]
    except (KeyError, ValueError, TypeError, AttributeError):
        return None


def unique(entries):
    seen = {}
    for league, row in entries:
        key = row.get("id")
        if valid_id(key):
            result = normalize(row, league)
            if key in seen and seen[key] != result:
                result = None
            seen[key] = result
    return sorted(r for r in seen.values() if r is not None)


def fixtures(get):
    catalog = pages(get, "leagues", "leagues")
    ids = [resolve(catalog, target)["id"] for target in TARGETS]
    if len(set(ids)) != 20:
        raise Stop
    for i, lid in enumerate(ids):
        season = "2026" if i == 15 else "2026/2027"
        path = f"leagues/{lid}/matches?" + urlencode(dict(season=season, status="played"))
        for row in pages(get, path, "matches", (lid, season)):
            yield i, row
