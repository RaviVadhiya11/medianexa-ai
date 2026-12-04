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

# Verify the provider host and API-version parsing without real credentials.
from unittest.mock import MagicMock
import tempfile
meta=MagicMock()
meta.__enter__.return_value=meta
meta.status_code=200
meta.json.return_value={'data':[{'permalink':'https://www.instagram.com/reel/Abcd_123/','media_type':'VIDEO','media_url':'https://scontent.example.cdninstagram.com/video.mp4'}]}
cdn=MagicMock()
cdn.__enter__.return_value=cdn
cdn.status_code=200
cdn.headers={'Content-Type':'video/mp4','Content-Length':'4'}
cdn.iter_content.return_value=[b'test']
with tempfile.TemporaryDirectory() as d, patch.dict(os.environ,{'IG_EXPORT_ACCESS_TOKEN':'test-token','IG_EXPORT_USER_ID':'123','IG_EXPORT_CODES':'Abcd_123','IG_GRAPH_VERSION':'v27.0'}), patch('instagram_export.requests.get',side_effect=[meta,cdn]) as get:
    target=Path(d)/'sample.mp4'
    get_video('https://www.instagram.com/reel/Abcd_123/',target,100)
    assert target.read_bytes()==b'test'
    assert get.call_args_list[0].args[0]=='https://graph.facebook.com/v27.0/123/media'
    assert 'headers' not in get.call_args_list[1].kwargs
print('PASS mocked Unified Login download')

# Distinguish a missing Reel, omitted media_url and an untrusted media host.
with tempfile.TemporaryDirectory() as d, patch.dict(os.environ,{'IG_EXPORT_ACCESS_TOKEN':'test-token','IG_EXPORT_USER_ID':'123','IG_EXPORT_CODES':'Abcd_123','IG_GRAPH_VERSION':'v27.0'}):
    cases=[
        ({'data':[]},404,'not found'),
        ({'data':[{'permalink':'https://www.instagram.com/reel/Abcd_123/','media_type':'VIDEO'}]},422,'without a downloadable media URL'),
        ({'data':[{'permalink':'https://www.instagram.com/reel/Abcd_123/','media_type':'VIDEO','media_url':'https://example.org/video.mp4'}]},502,'outside the approved CDN list'),
    ]
    for payload,status,message in cases:
        meta.json.return_value=payload
        with patch('instagram_export.requests.get',return_value=meta) as get:
            try: get_video('https://www.instagram.com/reel/Abcd_123/',Path(d)/'sample.mp4',100)
            except HTTPException as e:
                assert e.status_code==status and message in e.detail,(e.status_code,e.detail)
            else: raise AssertionError('Expected diagnostic error')
            assert get.call_count==1
print('PASS distinct Instagram failure diagnostics')
