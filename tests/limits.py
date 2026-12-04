import sys
from pathlib import Path
from unittest.mock import patch
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from fastapi import HTTPException
import app

def limited(fn):
    try: fn()
    except HTTPException as exc: assert exc.status_code==429
    else: raise AssertionError('Expected rate or quota rejection')

app.COUNTERS.clear()
with patch.object(app,'MEDIA_DAILY',3),patch.object(app,'AI_DAILY',1),patch.object(app,'GLOBAL_DAILY',4),patch.object(app,'GLOBAL_AI_DAILY',2):
    app.charge_quota('a',True,now=0)
    limited(lambda:app.charge_quota('a',True,now=0))
    app.charge_quota('a',now=0)
    app.charge_quota('a',now=0)
    limited(lambda:app.charge_quota('a',now=0))
    app.charge_quota('b',True,now=0)
    limited(lambda:app.charge_quota('c',now=0))
    app.charge_quota('a',True,now=86400)
app.REQUESTS.clear()
for _ in range(8): assert app.allow_request('a',now=0)
assert not app.allow_request('a',now=1)
assert app.allow_request('a',now=61)
print('PASS quota, daily reset and throttle checks')
