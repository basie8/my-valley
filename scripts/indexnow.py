#!/usr/bin/env python3
"""Tell IndexNow (Bing, Yandex, Seznam, Naver) the pages changed. Same approach as aurum-site."""
import json, urllib.request
HOST, KEY = 'my-valley.pages.dev', '23034d2133cc46993228ce0d31d00608'
body = json.dumps({'host': HOST, 'key': KEY, 'keyLocation': f'https://{HOST}/{KEY}.txt', 'urlList': [f'https://{HOST}{p}' for p in ('/', '/bushveld/', '/cape/', '/winter/')]}).encode()
req = urllib.request.Request('https://api.indexnow.org/indexnow', body, {'Content-Type': 'application/json; charset=utf-8'})
try:
    print('IndexNow:', urllib.request.urlopen(req, timeout=20).status)
except Exception as e:
    print('IndexNow failed:', e, getattr(e, 'read', lambda: b'')()[:300])
