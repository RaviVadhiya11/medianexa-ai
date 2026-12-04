"""Authorized single-creator Instagram video exports using Meta Graph API.
No scraping, login-cookie collection, user-controlled upstream host or redirects.
Only explicitly opted-in public post shortcodes are eligible.
"""
import os, re, time
from urllib.parse import urlsplit
import requests
from fastapi import HTTPException

def enabled():
    return bool(os.getenv('IG_EXPORT_ACCESS_TOKEN') and re.fullmatch(r'[0-9]+',os.getenv('IG_EXPORT_USER_ID','')) and os.getenv('IG_EXPORT_CODES','').strip())

def shortcode(url):
    try:
        p=urlsplit(url)
        if p.scheme!='https' or p.netloc.lower() not in {'instagram.com','www.instagram.com'}: raise ValueError()
        match=re.fullmatch(r'/(?:p|reel|reels|tv)/([A-Za-z0-9_-]{4,32})/?',p.path)
        if not match: raise ValueError()
        return match.group(1)
    except (ValueError,TypeError):
        raise HTTPException(400,'Paste an Instagram post or Reel URL.')

def trusted_cdn(url):
    try:
        p=urlsplit(url)
        host=p.hostname or ''
        return p.scheme=='https' and not p.username and not p.password and p.port in (None,443) and any(host.endswith('.'+s) for s in ('cdninstagram.com','fbcdn.net'))
    except (ValueError,TypeError): return False

def get_video(url, target, max_bytes):
    code=shortcode(url)
    if not enabled(): raise HTTPException(503,'Instagram direct export is not configured yet.')
    allowed={x.strip() for x in os.getenv('IG_EXPORT_CODES','').split(',') if x.strip()}
    if code not in allowed: raise HTTPException(403,'This post is not enabled for authorized downloads by the connected creator.')
    uid=os.environ['IG_EXPORT_USER_ID']
    version=os.getenv('IG_GRAPH_VERSION','v27.0')
    if not re.fullmatch(r'v[0-9]+\.[0-9]+',version): raise HTTPException(503,'Instagram API version is invalid.')
    endpoint=f'https://graph.facebook.com/{version}/{uid}/media'
    params={'fields':'id,media_type,media_url,permalink','limit':50}
    headers={'Authorization':'Bearer '+os.environ['IG_EXPORT_ACCESS_TOKEN']}
    media=None
    matched=False
    more=False
    deadline=time.monotonic()+65
    try:
        for _ in range(5):
            if time.monotonic()>deadline: raise HTTPException(504,'Instagram lookup timed out.')
            with requests.get(endpoint,params=params,headers=headers,timeout=(5,8),allow_redirects=False) as r:
                if r.status_code!=200: raise HTTPException(502,'Instagram API rejected the request. Check creator authorization and token.')
                payload=r.json()
            for item in payload.get('data',[]):
                try: found=shortcode(item.get('permalink',''))
                except HTTPException: continue
                if found==code:
                    matched=True
                    if item.get('media_type')!='VIDEO': raise HTTPException(422,'This post is not a single video.')
                    media=item.get('media_url'); break
            if matched: break
            paging=payload.get('paging',{})
            cursor=paging.get('cursors',{}).get('after')
            more=bool(paging.get('next') and cursor)
            if not more: break
            params['after']=cursor
        if not matched:
            if more: raise HTTPException(404,'Reel not found in the first 250 media entries of the connected account. Try a recent Reel from that account.')
            raise HTTPException(404,'Reel not found in the connected Instagram account media list. Verify that this account published it.')
        if not media:
            raise HTTPException(422,'Instagram returned this Reel without a downloadable media URL. Copyright, licensed audio, or download restrictions may apply. Try your own original Reel with downloads enabled.')
        if not trusted_cdn(media):
            raise HTTPException(502,'Instagram returned a media host outside the approved CDN list. The download was blocked for security.')
        with requests.get(media,stream=True,timeout=(5,12),allow_redirects=False) as r:
            if r.status_code!=200 or not r.headers.get('Content-Type','').lower().startswith('video/'):
                raise HTTPException(502,'Instagram did not return a downloadable video.')
            declared=r.headers.get('Content-Length')
            if declared and (not declared.isdecimal() or int(declared)>max_bytes): raise HTTPException(413,'Video exceeds 100 MB.')
            size=0
            with target.open('wb') as f:
                for chunk in r.iter_content(65536):
                    if time.monotonic()>deadline: raise HTTPException(504,'Instagram download timed out.')
                    size+=len(chunk)
                    if size>max_bytes: raise HTTPException(413,'Video exceeds 100 MB.')
                    f.write(chunk)
            if not size: raise HTTPException(502,'Instagram returned an empty video.')
    except (requests.RequestException, ValueError, TypeError, KeyError):
        raise HTTPException(502,'Instagram export unavailable. Check the provider configuration.')
