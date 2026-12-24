"""Makes the four pages readable to search engines: titles, descriptions, structured data, sitemap, llms.txt,
and the text the valley pages build by script written into the HTML. Run after assemble.py. Needs Playwright.
usage: python3 scripts/seo.py"""
import datetime, functools, html, http.server, json, pathlib, re, threading
from playwright.sync_api import sync_playwright
R = pathlib.Path(__file__).resolve().parent.parent / 'public'
B = 'https://my-valley.pages.dev'
BING = '37552B4DCFF645B63D80EA9591926722'
TODAY = datetime.date.today().isoformat()
PG = {
  '': dict(name='My Valley', title='My Valley: living nature scenes to learn from, relax with or use as a screensaver', img='/img/share.jpg',
    desc='Three free, living nature scenes in your browser: a South African bushveld safari, the beaches of Cape Town and a snowy winter valley. Learn about wildlife, relax to nature sounds, or run them as a screensaver.',
    kw='nature scene, relaxing nature sounds, nature screensaver, ambient video alternative, wildlife education, safari, ocean waves, Table Mountain, winter landscape, live wallpaper for TV',
    about=['Nature', 'Wildlife', 'Relaxation', 'Screensaver', 'Savanna', 'Ocean', 'Winter']),
  'bushveld': dict(name='The Bushveld', title='The Bushveld: living South African safari scene, animal facts and screensaver', img='/img/share-bushveld.jpg',
    desc='A living South African safari in your browser: the Big Five and 28 animals, bushveld trees, seasons, thunderstorms, a boma fire and real Kruger sounds. For learning, relaxing or a safari screensaver.',
    kw='South African safari, bushveld, Big Five, Kruger National Park animals, savanna animals for kids, African nature sounds, safari screensaver, campfire screensaver, marula tree, baobab',
    about=['Bushveld', 'Big Five game', 'Kruger National Park', 'Savanna', 'Thunderstorm', 'Relaxation', 'Screensaver'],
    teaches=['The Big Five and other South African safari animals, with size and behaviour', 'When savanna animals feed, drink, rest and sleep', 'Bushveld trees and how they change through the year', 'Bushveld seasons and summer thunderstorms', 'Moon phases seen from the southern hemisphere']),
  'cape': dict(name='The Cape Shore', title='The Cape Shore: living Cape Town beach scene with Table Mountain, whales and penguins', img='/img/share-cape.jpg',
    desc='A living Cape Town beach in your browser: seven beaches from Blouberg and Clifton to Boulders, Table Mountain, breaking waves, whales, dolphins, seals and penguins. For learning, relaxing or an ocean screensaver.',
    kw='Cape Town beach, Table Mountain, Bloubergstrand, Clifton, Camps Bay, Boulders Beach penguins, southern right whale, whale season Cape Town, ocean screensaver, relaxing wave sounds, Marine Big Five',
    about=['Table Mountain', 'Cape Town', 'Atlantic Ocean', 'African penguin', 'Southern right whale', 'Beach', 'Relaxation', 'Screensaver'],
    teaches=['Whales, dolphins, seals, penguins and shorebirds of the Cape, with size and behaviour', 'The best months to see whales, flowers, sanderlings and the tablecloth around Cape Town', 'How the south-easter makes the tablecloth cloud on Table Mountain', 'Cape seasons, winter cold fronts and sea fog', 'Moon phases and stars seen from the southern hemisphere']),
  'winter': dict(name='The Winter Valley', title='The Winter Valley: relaxing snow scene, winter wildlife facts and screensaver', img='/img/share-winter.jpg',
    desc='A living winter landscape in your browser: a wooden hut, river, falling snow, blizzards, northern lights and 19 animals. Relax to nature sounds, learn how wildlife survives winter, or use it as a snow screensaver.',
    kw='relaxing snow scene, snow screensaver, winter ambience, northern lights, winter nature sounds, cosy cabin in snow, how animals survive winter, moon phases',
    about=['Winter', 'Snow', 'Aurora', 'Wildlife', 'Relaxation', 'Screensaver'],
    teaches=['How animals survive winter in Canada, Lapland, Norway, the Alps and Hokkaido', 'How snow builds up in storms and melts in sunshine', 'Moon phases and the northern lights', 'How winter weather changes through a day']),
}
USE = {
  'bushveld': ('Learn, relax or leave it on screen', [
    ('For learning', 'Sizes and behaviour for 28 animals, notes on 10 bushveld trees, four seasons, eight moon phases and the storms of the South African summer. Children can tap animals in the scene and tick them off in a field journal. The animals follow a researched daily routine, so a class can watch who drinks at dawn and who rests at noon.'),
    ('For relaxing', 'Real recordings of birdsong, wind, rain and a crackling fire play along with the scene. Set the pace to calm, sit by the boma fire after dark, and use it for winding down, reading or quiet background company.'),
    ('As a screensaver', 'Press TV for the full screen with nothing but the view. It never repeats exactly, can show a clock, and has a sleep timer from 15 minutes to 2 hours. It runs in the browser on a computer, tablet, phone or smart TV that supports 3D graphics, with nothing to install.')]),
  'cape': ('Learn, relax or leave it on screen', [
    ('For learning', 'Sizes and behaviour for 32 animals of the beach, the rocks and the sea, plants of the dunes, the Marine Big Five, and a calendar of the best months to see each of them for real. Children can tap animals in the scene and tick them off in a field journal.'),
    ('For relaxing', 'Waves, wind, gulls and a crackling fire follow the weather and the surf. Set the pace to calm, sit by the fire on the sand after dark, and use it for winding down, reading or falling asleep.'),
    ('As a screensaver', 'Press TV for the full screen with nothing but the view. It never repeats exactly, can show a clock, and has a sleep timer from 15 minutes to 2 hours. It runs in the browser on a computer, tablet, phone or smart TV that supports 3D graphics, with nothing to install.')]),
  'winter': ('Learn, relax or leave it on screen', [
    ('For learning', 'Short facts on how 19 animals get through winter, five cold regions of the world, eight moon phases, and snow that builds up and melts with the weather. Children can tap animals in the scene and tick them off in a field journal.'),
    ('For relaxing', 'Wind, river, rain, owls and the crackle of the hut’s fire follow the weather. Set the pace to calm and let the snow fall while you read, rest or fall asleep.'),
    ('As a screensaver', 'Press TV for the full screen with nothing but the view. It never repeats exactly, can show a clock, and has a sleep timer from 15 minutes to 2 hours. It runs in the browser on a computer, tablet, phone or smart TV that supports 3D graphics, with nothing to install.')]),
}
def ld(k):
    p = PG[k]; u = f'{B}/{k}/' if k else B + '/'; img = B + p['img']
    site = {'@type': 'WebSite', '@id': B + '/#site', 'url': B + '/', 'name': 'My Valley', 'inLanguage': 'en-GB', 'description': PG['']['desc']}
    page = {'@type': 'WebPage', '@id': u + '#page', 'url': u, 'name': p['title'], 'description': p['desc'], 'inLanguage': 'en-GB', 'isPartOf': {'@id': B + '/#site'}, 'dateModified': TODAY, 'keywords': p['kw'], 'about': [{'@type': 'Thing', 'name': a} for a in p['about']], 'primaryImageOfPage': {'@type': 'ImageObject', 'url': img, 'width': 1200, 'height': 630}}
    g = [site, page]
    if k:
        g.append({'@type': ['WebApplication', 'LearningResource'], '@id': u + '#app', 'url': u, 'name': p['name'], 'description': p['desc'], 'image': img, 'inLanguage': 'en-GB', 'applicationCategory': 'EducationalApplication', 'applicationSubCategory': 'Relaxation and screensaver', 'operatingSystem': 'Any', 'browserRequirements': 'Requires JavaScript and WebGL 2', 'isAccessibleForFree': True, 'offers': {'@type': 'Offer', 'price': '0', 'priceCurrency': 'GBP'}, 'learningResourceType': 'Interactive simulation', 'educationalUse': ['Self study', 'Classroom activity'], 'interactivityType': 'mixed', 'teaches': p['teaches'], 'featureList': ['Full-screen TV mode with sleep timer', 'Nature sounds', 'Animal and season facts', 'Weather, seasons and moon phases'], 'mainEntityOfPage': {'@id': u + '#page'}})
        g.append({'@type': 'BreadcrumbList', 'itemListElement': [{'@type': 'ListItem', 'position': 1, 'name': 'My Valley', 'item': B + '/'}, {'@type': 'ListItem', 'position': 2, 'name': p['name'], 'item': u}]})
    else:
        page['mainEntity'] = {'@type': 'ItemList', 'itemListElement': [{'@type': 'ListItem', 'position': i + 1, 'url': f'{B}/{q}/', 'name': PG[q]['name']} for i, q in enumerate(('bushveld', 'cape', 'winter'))]}
    return json.dumps({'@context': 'https://schema.org', '@graph': g}, ensure_ascii=False).replace('</', '<\\/')
def head(h, k):
    p = PG[k]; e = html.escape; u = f'{B}/{k}/' if k else B + '/'
    h = re.sub(r'<!--seo-->.*?<!--/seo-->\n?', '', h, flags=re.S)
    h = re.sub(r'<title>.*?</title>\n?', '', h, count=1, flags=re.S)
    h = re.sub(r'<meta (?:name="(?:description|claude:search|twitter:card)"|property="og:[a-z]+")[^>]*>\n?', '', h)
    t = f'''<!--seo--><title>{e(p['title'])}</title>
<meta name="description" content="{e(p['desc'])}">
<meta name="keywords" content="{e(p['kw'])}">
<meta name="robots" content="index, follow, max-image-preview:large">
<meta name="msvalidate.01" content="{BING}">
<link rel="canonical" href="{u}">
<meta property="og:type" content="website"><meta property="og:site_name" content="My Valley"><meta property="og:title" content="{e(p['title'])}">
<meta property="og:description" content="{e(p['desc'])}"><meta property="og:url" content="{u}">
<meta property="og:image" content="{B}{p['img']}"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">
<script type="application/ld+json">{ld(k)}</script><!--/seo-->
'''
    a = '<meta name="viewport" content="width=device-width,initial-scale=1">\n'
    assert h.count(a) == 1; return h.replace(a, a + t)
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(s, *a): pass
IDS = {'cape': ['stages', 'seas', 'regions', 'flora', 'snds', 'five', 'fauna'], 'bushveld': ['stages', 'seas', 'regions', 'flora', 'snds', 'five', 'fauna'], 'winter': ['stages', 'regions', 'snds', 'fauna']}
GET = '''i=>[...document.getElementById(i).children].map(c=>{const h=[...c.querySelectorAll('h3,p,b,span')].filter(e=>!e.querySelector('h3,p,b,span'));return h.length?h.map(e=>{const t=e.tagName=='H3'?'h3':'p',d=document.createElement('i');d.textContent=e.textContent;return `<${t}>${d.innerHTML}</${t}>`}).join(''):'<li>'+c.textContent.trim()+'</li>'}).filter(x=>x!='<li></li>').join('\\n')'''
def main():
    srv = http.server.ThreadingHTTPServer(('127.0.0.1', 8233), functools.partial(Q, directory=str(R))); threading.Thread(target=srv.serve_forever, daemon=True).start()
    with sync_playwright() as w:
        b = w.chromium.launch(args=['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'])
        for k, ids in IDS.items():
            f = R / k / 'index.html'; h = f.read_text(); g = b.new_page(); g.add_init_script('window.PX=16000'); g.goto(f'http://127.0.0.1:8233/{k}/'); g.wait_for_timeout(5000)
            cut = h.index('<script>'); top, rest = h[:cut], h[cut:]
            for i in ids:
                t = g.evaluate(GET, i); assert len(t) > 30, (k, i, t)
                top, n = re.subn(rf'(<(div|ul)[^>]*\bid="{i}"[^>]*>)(</\2>)', lambda m: m[1] + '\n' + t + '\n' + m[3], top); assert n == 1 or t.split('\n')[0] in top, (k, i, n)
            if 'id="use"' not in top:
                t, L = USE[k]; top = top.replace('<footer>', f'<section class="band" id="use"><div class="in"><h2>{t}</h2>' + ''.join(f'<h3 style="margin-top:30px">{a}</h3><p>{c}</p>' for a, c in L) + '</div></section>\n<footer>', 1)
            f.write_text(head(top + rest, k)); print(k, 'text written')
        b.close()
    f = R / 'index.html'; f.write_text(head(f.read_text(), ''))
    x = ['<?xml version="1.0" encoding="UTF-8"?>', '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:image="http://www.google.com/schemas/sitemap-image/1.1">']
    for k in PG:
        d = R / k if k else R / 'img'; im = sorted(p.relative_to(R).as_posix() for p in [*d.glob('*.webp'), *d.glob('share*.jpg')] if not p.stem.endswith('-s'))
        x.append(f'<url><loc>{B}/{k + "/" if k else ""}</loc><lastmod>{TODAY}</lastmod>' + ''.join(f'<image:image><image:loc>{B}/{i}</image:loc></image:image>' for i in im) + '</url>')
    (R / 'sitemap.xml').write_text('\n'.join(x) + '\n</urlset>\n')
    o = ['# My Valley', '', '> ' + PG['']['desc'], '', 'Free to use, no account, nothing to install. Needs a browser with 3D graphics (WebGL 2).', '', '## Pages', '']
    for k in ('bushveld', 'cape', 'winter'): o.append(f"- [{PG[k]['name']}]({B}/{k}/): {PG[k]['desc']}")
    for k in ('bushveld', 'cape', 'winter'):
        o += ['', f"## {PG[k]['name']}", '', 'Teaches:'] + ['- ' + t for t in PG[k]['teaches']] + [''] + [f'- {a}: {c}' for a, c in USE[k][1]]
    (R / 'llms.txt').write_text('\n'.join(o) + '\n')
if __name__ == '__main__': main()
