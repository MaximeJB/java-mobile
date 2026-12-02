"""Suit la barre de progression de Java. Usage : python3 tools/test_progression.py normal|coupe [chromium|webkit] [URL]
   coupe : simule un téléchargement figé (les requêtes vers CheerpJ ne répondent plus) pour vérifier l alerte « bloqué »."""
import os, sys, time
from playwright.sync_api import sync_playwright
U = (sys.argv[3] if len(sys.argv) > 3 else 'https://maximejb.github.io/java-mobile/')
mode = sys.argv[1]
eng = sys.argv[2] if len(sys.argv) > 2 else 'chromium'
with sync_playwright() as p:
    kw = {'proxy': {'server': os.environ['HTTPS_PROXY'], 'bypass': 'localhost,127.0.0.1'}}
    if eng == 'chromium': kw['executable_path'] = '/usr/bin/google-chrome'
    b = getattr(p, eng).launch(**kw)
    ctx = b.new_context(viewport={'width': 375, 'height': 740}, is_mobile=True, has_touch=True)
    n = {'cj': 0}
    def route(r):
        n['cj'] += 1
        if mode == 'coupe' and n['cj'] > 25:
            return  # ne répond jamais : simule un téléchargement figé
        r.continue_()
    ctx.route('**/cjrtnc.leaningtech.com/**', route)
    pg = ctx.new_page()
    pg.goto(U); pg.wait_for_selector('.dialogue'); pg.click('.dialogue .principal')
    t0 = time.time(); last = None
    while time.time() - t0 < (75 if mode == 'coupe' else 90):
        st = pg.evaluate("[document.querySelector('#javaState').textContent, document.querySelector('#progresJava span').style.width, !document.getElementById('bandeauJava').hidden, JSON.stringify(window.__jm ? Object.assign({etape: window.__jm.Java.etape()}, window.__jm.Java.progres) : null)]")
        if st[:3] != last:
            print(f'{time.time()-t0:5.1f}s', st[0], st[1], 'bandeau' if st[2] else '', st[3][:90], flush=True); last = st[:3]
        if 'prêt' in st[0]: break
        time.sleep(0.5)
    if mode == 'coupe':
        pg.screenshot(path='/tmp/bloque.png')
        print(pg.inner_text('#bandeauJava')[:200])
    else:
        pg.screenshot(path='/tmp/progres-fin.png')
    print('requêtes cheerpj :', n['cj'])
    b.close()
