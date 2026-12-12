"""Header-only, one request. Never read or print the response body."""
import os
import re
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime
from http.client import HTTPSConnection


def safe(name, value):
    if value is None:
        return 'absent'
    if name == 'Date':
        try:
            stamp = parsedate_to_datetime(value)
            if stamp.tzinfo:
                return stamp.astimezone(timezone.utc).isoformat()
        except (ValueError, OverflowError, TypeError):
            pass
    elif re.fullmatch('[0-9]{1,13}', value):
        return str(int(value))
    elif name == 'X-Quota-Reset' and re.fullmatch(
            r'\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d(?:\.\d{1,6})?(?:Z|[+-]\d\d:\d\d)', value):
        try:
            return datetime.fromisoformat(value.replace('Z', '+00:00')).isoformat()
        except ValueError:
            pass
    return 'present-unrecognized'


def probe():
    stage = 'configuration'
    status = None
    try:
        key = os.environ['PITCH_API_KEY']
        if not key:
            raise ValueError
        stage = 'request'
        conn = HTTPSConnection('api.pitchapi.dev', timeout=20)
        conn.request('GET', '/v1/leagues', headers={'X-API-KEY': key})
        stage = 'response'
        res = conn.getresponse()
        status = res.status
        if status == 200:
            stage = 'quota'
            for field in ('Date','X-Quota-Limit','X-Quota-Remaining','X-Quota-Reset'):
                print('Diagnostic', field, safe(field, res.getheader(field)))
        conn.close()
        print('Diagnostic HTTP', status, stage)
        return status == 200
    except Exception as error:
        print('Diagnostic HTTP', status, stage, type(error).__name__)
        return False


if __name__ == '__main__':
    raise SystemExit(0 if probe() else 1)
