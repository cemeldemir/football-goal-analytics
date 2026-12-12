"""FGA-016. Eligibility for one historical event used as a feature, never the target."""
from dataclasses import dataclass
from datetime import datetime
from decimal import Decimal


@dataclass(frozen=True)
class History:
    identity: str
    kickoff: datetime
    status: str
    score: tuple
    score_observed: datetime | None
    score_ingested: datetime | None
    identity_known: datetime | None
    standard_90: bool
    clear: bool
    xg: tuple = (None, None)
    stats_observed: datetime | None = None
    stats_ingested: datetime | None = None
    stats_clear: bool = False


@dataclass(frozen=True)
class Mask:
    score: bool
    xg: bool
    reasons: tuple


def aware(t):
    return isinstance(t,datetime) and t.utcoffset() is not None


def eligible(row, target, cutoff, target_kickoff):
    if not all(map(aware,(cutoff,target_kickoff))) or cutoff >= target_kickoff:
        raise ValueError('invalid forecast cutoff')
    reasons=[]
    if not target or not row.identity or row.identity==target:
        reasons.append('target_or_missing')
    if row.clear is not True or row.standard_90 is not True or row.status!='finished':
        reasons.append('quality_or_settlement')
    if not aware(row.identity_known) or row.identity_known>=cutoff:
        reasons.append('identity_unavailable')
    if not isinstance(row.score,tuple) or len(row.score)!=2 or any(type(x) is not int or not 0<=x<=99 for x in row.score):
        reasons.append('invalid_score')
    times=(row.kickoff,row.score_observed,row.score_ingested)
    if not all(map(aware,times)) or not row.kickoff<row.score_observed<=row.score_ingested<cutoff:
        reasons.append('score_unavailable')
    score_ok=not reasons
    if (row.stats_clear is not True or not isinstance(row.xg,tuple) or len(row.xg)!=2
        or any(not isinstance(x,(Decimal,int,float)) or isinstance(x,bool)
               or not Decimal(str(x)).is_finite() or not 0<=x<=200 for x in row.xg)):
        reasons.append('missing_or_disputed_xg')
    if not all(map(aware,(row.kickoff,row.stats_observed,row.stats_ingested))) or not (
            row.kickoff<row.stats_observed<=row.stats_ingested<cutoff):
        reasons.append('stats_unavailable')
    return Mask(score_ok,not reasons,tuple(reasons))
