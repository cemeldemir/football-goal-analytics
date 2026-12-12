"""FGA-005.1. Aggregate-only output. No artifacts, exports or provider logs."""
import os
from discovery import Client
from results import fixtures, unique, END
from verify_rows import verify

if __name__ == "__main__":
    if (os.getenv("GITHUB_REPOSITORY"), os.getenv("GITHUB_REF"), os.getenv("GITHUB_EVENT_NAME")) != (
            "cemeldemir/football-goal-analytics", "refs/heads/uat/fga-005", "push"):
        raise SystemExit(1)
    try:
        client = Client(21)
        rows = unique(fixtures(client.get))
        del os.environ["PITCH_API_KEY"]
        print("VERIFIED",21-client.left,len(rows),sum(r[0]==END.isoformat() for r in rows),
              sum(min(r[-2:])>0 for r in rows))
        verify(rows)
    except Exception:
        raise SystemExit("Snapshot verification incomplete") from None
