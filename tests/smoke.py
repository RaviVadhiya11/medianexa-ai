from pathlib import Path
import sys, subprocess, tempfile, os
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from fastapi.testclient import TestClient
from app import app
from unittest.mock import patch

with tempfile.TemporaryDirectory() as d:
    root=Path(d); source=root/'sample.mp4'
    subprocess.run(['ffmpeg','-v','error','-y','-f','lavfi','-i','testsrc2=size=320x180:rate=12','-f','lavfi','-i','sine=frequency=440:sample_rate=44100','-t','2','-c:v','libx264','-pix_fmt','yuv420p','-c:a','aac',str(source)],check=True)
    c=TestClient(app); assert c.get('/').status_code==200
    assert c.get('/api/status').json()['media']
    def post(t,o='',**kw):
        data={'tool':t,'option':o,'start':'0','end':'1','consent':'yes'};data.update(kw)
        with patch('app.allow_request',return_value=True), source.open('rb') as f: return c.post('/api/process',files={'file':('sample.mp4',f,'video/mp4')},data=data)
    cases=[('convert','mp4'),('convert','webm'),('convert','mov'),('compress','small'),('compress','quality'),('compress','balanced'),('resize','480'),('trim',''),('extract','mp3'),('extract','wav'),('mute',''),('denoise',''),('enhance',''),('thumbnail',''),('rotate','right'),('gif',''),('normalize','')]
    for tool,option in cases:
        r=post(tool,option); assert r.status_code==200,(tool,r.text)
        if tool=='compress': assert len(r.content)<source.stat().st_size, (option,len(r.content),source.stat().st_size)
        name=r.headers['content-disposition'].split('filename="')[1].rstrip('"'); target=root/name; target.write_bytes(r.content)
        subprocess.run(['ffprobe','-v','error','-show_format',str(target)],stdout=subprocess.DEVNULL,check=True)
        print('PASS',tool,option,len(r.content))
    assert post('convert','mp4',consent='no').status_code==400
    assert post('captions').status_code==400
    if not os.getenv('GROQ_API_KEY'): assert post('captions',ai_consent='yes').status_code==503
    print('PASS consent and configuration checks')
