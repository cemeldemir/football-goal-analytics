"""Daily finished counts only. No individual records or scores."""
from datetime import date, timedelta
from discovery import Client, TARGETS, pages, resolve, valid_id, urlencode, os

if __name__ == "__main__":
    if (os.getenv("GITHUB_REPOSITORY"), os.getenv("GITHUB_REF"), os.getenv("GITHUB_EVENT_NAME")) != (
            "cemeldemir/football-goal-analytics", "refs/heads/uat/fga-005", "push"):
        raise SystemExit(1)
    try:
        get = Client(21).get
        rows = pages(get, "leagues", "leagues")
        for n, target in enumerate(TARGETS, 1):
            lid = resolve(rows, target)["id"]
            season = "2026" if n == 16 else "2026/2027"
            path = f"leagues/{lid}/matches?" + urlencode(dict(season=season, status="played"))
            matches = pages(get, path, "matches", (lid, season))
            dates = [date.fromisoformat(r["date"]) for r in matches if r["status"] == "finished"]
            ids = {r["id"] for r in matches if r["status"] == "finished" and valid_id(r["id"])}
            if len(ids) != len(dates):
                raise ValueError
            print("DAILY", n, *(dates.count(date(2026, 12, 11)-timedelta(days=i)) for i in range(28)))
    except Exception:
        raise SystemExit("Daily counts unavailable") from None
