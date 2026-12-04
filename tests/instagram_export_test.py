import os,sys
from pathlib import Path
from unittest.mock import patch
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from fastapi import HTTPException
from instagram_export import shortcode,trusted_cdn,enabled,get_video
assert shortcode('https://www.instagram.com/reel/Abcd_123/?igsh=example')=='Abcd_123'
for u in ['https://instagram.com.evil.test/reel/Abcd_123/','https://instagram.com@evil.test/reel/Abcd_123/','http://instagram.com/reel/Abcd_123/','https://instagram.com/stories/foo/123/']:
    try: shortcode(u)
    except HTTPException as e: assert e.status_code==400
    else: raise AssertionError(u)
assert trusted_cdn('https://scontent.example.cdninstagram.com/video.mp4')
assert not trusted_cdn('https://cdninstagram.com.evil.test/video.mp4')
assert not trusted_cdn('https://127.0.0.1/video.mp4')
with patch.dict(os.environ,{'IG_EXPORT_ACCESS_TOKEN':'','IG_EXPORT_USER_ID':'','IG_EXPORT_CODES':''}):
    assert not enabled()
    try: get_video('https://instagram.com/reel/Abcd_123/',None,100)
    except HTTPException as e: assert e.status_code==503
    else: raise AssertionError('Expected configuration error')
print('PASS authorized export URL validation and disabled state')
