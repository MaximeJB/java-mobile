"""Test de bout en bout de l'app dans Chrome sans interface, en taille téléphone.

Usage : python3 tools/test_navigateur.py URL [--complet] [--moteur chromium|webkit]
  URL : par exemple http://localhost:8080/java-mobile/ ou https://maximejb.github.io/java-mobile/
  --complet : vérifie aussi les 40 exercices dans le navigateur (solution, squelette, erreur fréquente)
Écrit tools/rapport-navigateur.json (ou rapport-navigateur-complet.json) et des captures dans /tmp/jm-captures.
"""
import json
import os
import sys
import time
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent.parent
URL = sys.argv[1]
COMPLET = '--complet' in sys.argv
MOTEUR = sys.argv[sys.argv.index('--moteur') + 1] if '--moteur' in sys.argv else 'chromium'
PLAGE = sys.argv[sys.argv.index('--plage') + 1] if '--plage' in sys.argv else None
SANS_BASE = '--sans-base' in sys.argv
COURS = sys.argv[sys.argv.index('--cours') + 1] if '--cours' in sys.argv else None
SEULEMENT_COURS = '--seulement-cours' in sys.argv
CAPT = Path('/tmp/jm-captures')
CAPT.mkdir(exist_ok=True)
rapport = {'url': URL, 'moteur': MOTEUR, 'controles': [], 'mesures': {}}


def ctrl(cid, ok, detail=''):
    rapport['controles'].append({'id': cid, 'ok': bool(ok), 'detail': str(detail)[:500]})
    print(('OK  ' if ok else 'KO  ') + cid + ' — ' + str(detail)[:160], flush=True)


def attendre(page, js, timeout=240):
    t0 = time.time()
    while time.time() - t0 < timeout:
        try:
            if page.evaluate(js):
                return time.time() - t0
        except Exception:
            pass
        time.sleep(0.5)
    return None


def poser_code(page, index, code):
    page.evaluate("""([i, code]) => {
        const zones = [...document.querySelectorAll('.panneau')];
        const ta = zones[i].querySelector('textarea');
        ta.value = code; ta.dispatchEvent(new Event('input', {bubbles: true}));
    }""", [index, code])


def cliquer_verifier(page):
    page.click('[data-attente-java]')
    return attendre(page, "!document.querySelector('[data-attente-java]').classList.contains('occupe') && document.querySelector('.zone-resultats').children.length > 0", 180)


def base(page, t0):
    page.wait_for_selector('.dialogue', timeout=30000)
    ctrl('D2-intro', page.inner_text('.dialogue').startswith('Bienvenue'), 'mode d\'emploi au premier lancement')
    page.screenshot(path=str(CAPT / '01-bienvenue.png'))
    page.click('.dialogue .principal')
    page.wait_for_selector('.items .item')
    n_items = page.evaluate("document.querySelectorAll('.items .item').length")
    n_ex = page.evaluate("document.querySelectorAll('.items .item.exercice').length")
    n_no = page.evaluate("document.querySelectorAll('.items .item.notion').length")
    ctrl('A6-contenu', n_ex == 40 and n_no == 13, f'{n_ex} exercices, {n_no} notions ({n_items} éléments)')
    sw = page.evaluate("document.documentElement.scrollWidth")
    ctrl('B1-liste-375', sw <= 375, f'scrollWidth={sw}')
    etat_charge = page.inner_text('#javaState')
    ctrl('B5-etat-visible', 'Java' in etat_charge, etat_charge)
    page.screenshot(path=str(CAPT / '02-liste.png'), full_page=False)
    duree = attendre(page, "document.querySelector('#javaState').classList.contains('pret')", 300)
    rapport['mesures']['preparation_java_s'] = round(time.time() - t0, 1)
    ctrl('B5-java-pret', duree is not None, f'Java prêt après {rapport["mesures"]["preparation_java_s"]} s (depuis l\'ouverture)')

    # ---- Exercice 1 : squelette (erreur de compilation), puis faute, puis solution
    page.goto(URL + '#ex01')
    page.wait_for_selector('.panneau textarea')
    attrs = page.evaluate("""() => { const t = document.querySelector('.zone-code');
        return {ac: t.getAttribute('autocapitalize'), co: t.getAttribute('autocorrect'), sp: t.getAttribute('spellcheck'),
                fs: parseFloat(getComputedStyle(t).fontSize), vp: document.querySelector('meta[name=viewport]').content}; }""")
    ctrl('B2-clavier', attrs['ac'] == 'off' and attrs['co'] == 'off' and attrs['sp'] == 'false' and attrs['fs'] >= 16 and 'maximum-scale=1' in attrs['vp'], attrs)
    sw = page.evaluate("document.documentElement.scrollWidth")
    ctrl('B1-exercice-375', sw <= 375, f'scrollWidth={sw}')
    data = page.evaluate("window.__jm.items.find(i => i.id === 'ex01')")
    poser_code(page, 0, data['solution'][0]['code'].replace("indexOf('-'));", "indexOf('-'))"))
    d = cliquer_verifier(page)
    txt = page.inner_text('.zone-resultats')
    rapport['mesures']['verifier_ex01_point_virgule_s'] = round(d or -1, 1)
    etats_c2 = ['compilation' if 'ne compile pas' in txt else '?']
    ctrl('A8-erreur-compilation', 'ne compile pas' in txt and 'point-virgule' in txt and 'ligne' in txt, txt[:200])
    marque = page.evaluate("document.querySelectorAll('.gouttiere .marque').length")
    ctrl('A8-ligne-marquee', marque >= 1, f'{marque} ligne(s) marquée(s)')
    page.screenshot(path=str(CAPT / '03-erreur-compilation.png'))
    data = page.evaluate("window.__jm.items.find(i => i.id === 'ex01')")
    faute = data['variante_erreur'][0]['code']
    poser_code(page, 0, faute)
    d = cliquer_verifier(page)
    txt = page.inner_text('.zone-resultats')
    rapport['mesures']['verifier_ex01_faute_s'] = round(d or -1, 1)
    etats_c2.append('echec' if ('tests réussis' in txt and 'Bravo' not in txt) else '?')
    ctrl('A4-test-rate', 'tests réussis' in txt and 'attendu' in txt and 'obtenu' in txt, txt[:220])
    page.screenshot(path=str(CAPT / '04-test-rate.png'))
    poser_code(page, 0, data['solution'][0]['code'])
    d = cliquer_verifier(page)
    txt = page.inner_text('.zone-resultats')
    rapport['mesures']['verifier_ex01_solution_s'] = round(d or -1, 1)
    etats_c2.append('reussite' if 'Bravo' in txt else '?')
    ctrl('A4-test-reussi', 'Bravo' in txt, txt[:120])
    ctrl('C2-pas-de-cache', etats_c2 == ['compilation', 'echec', 'reussite'], f'trois vérifications successives : {etats_c2}')
    ctrl('B6-temps', d is not None and d < 10, f'vérification en {round(d or -1, 1)} s une fois Java prêt')
    page.screenshot(path=str(CAPT / '05-reussi.png'))

    # ---- Persistance
    page.reload()
    page.wait_for_selector('.panneau textarea')
    val = page.evaluate("document.querySelector('.panneau textarea').value")
    ctrl('A10-sauvegarde', 'substring' in val, 'le code tapé est revenu après rechargement')
    page.goto(URL + '#liste')
    page.wait_for_selector('.items')
    ok_liste = page.evaluate("document.querySelector('a[href=\"#ex01\"]').classList.contains('reussi')")
    reprendre = page.evaluate("!!document.querySelector('.reprendre')")
    ctrl('B8-navigation', ok_liste and reprendre, f'ex01 marqué réussi={ok_liste}, bouton Reprendre={reprendre}')

    # ---- Exercice avec classe (15) : onglets
    page.goto(URL + '#ex15')
    page.wait_for_selector('.fichiers button')
    onglets = page.evaluate("[...document.querySelectorAll('.fichiers button')].map(b => b.textContent.trim())")
    ctrl('A2-onglets', len(onglets) == 2, onglets)
    page.screenshot(path=str(CAPT / '06-ex15.png'))

    # ---- Aide graduée
    page.click('[data-a="aide"]')
    page.click('[data-a="aide"]')
    page.click('[data-a="aide"]')
    n_aides = page.evaluate("document.querySelectorAll('.zone-aide .aide').length")
    page.click('[data-a="aide"]')
    dlg = page.evaluate("!!document.querySelector('.dialogue')")
    page.click('.dialogue .principal')
    n_aides2 = page.evaluate("document.querySelectorAll('.zone-aide .aide').length")
    ctrl('A9-aide-graduee', n_aides == 3 and dlg and n_aides2 == 4, f'3 niveaux puis confirmation avant la solution : {n_aides}, {dlg}, {n_aides2}')
    ctrl('B9-confirmation', dlg, 'confirmation avant la solution')

    # ---- Notion : exemple exécuté
    page.goto(URL + '#notion-N2')
    page.wait_for_selector('.notion-page')
    page.click('.notion-page [data-attente-java]')
    attendre(page, "document.querySelector('.notion-page .sortie') !== null", 120)
    sortie = page.evaluate("(document.querySelector('.notion-page .sortie')||{}).innerText || ''")
    ctrl('A3-notion-exemple', '3' in sortie and 'true' in sortie, sortie.replace('\n', ' | '))

    # ---- Code libre : Scanner, accents, boucle infinie, exception, plusieurs classes
    page.goto(URL + '#libre')
    page.wait_for_selector('.libre textarea.zone-code')
    def lancer_libre(code, entree=''):
        page.evaluate("""([code, entree]) => {
            const ta = document.querySelector('.libre textarea.zone-code');
            ta.value = code; ta.dispatchEvent(new Event('input', {bubbles: true}));
            const e = document.querySelector('.entree textarea'); e.value = entree; e.dispatchEvent(new Event('input', {bubbles: true}));
        }""", [code, entree])
        page.click('.libre [data-attente-java]')
        attendre(page, "!document.querySelector('.libre [data-attente-java]').classList.contains('occupe') && document.querySelector('.zone-resultats').children.length > 0", 120)
        return page.inner_text('.zone-resultats')
    t = lancer_libre('import java.util.Scanner;\npublic class Main {\n    public static void main(String[] args) {\n        Scanner sc = new Scanner(System.in);\n        String p = sc.nextLine();\n        int n = sc.nextInt();\n        System.out.println("Salut " + p + " : " + (n * 2) + " é à ç");\n    }\n}\n', 'Nas\n21\n')
    ctrl('A11-scanner', 'Salut Nas : 42' in t, t[:120])
    ctrl('C3-accents', 'é à ç' in t, t[:120])
    ctrl('A5-code-libre', 'Sortie' in t, 'programme libre exécuté')
    page.screenshot(path=str(CAPT / '07-libre.png'))
    t0b = time.time()
    t = lancer_libre('public class Boucle {\n    public static void main(String[] args) {\n        int i = 0;\n        while (i < 10) {\n            System.out.print("");\n        }\n    }\n}\n')
    dt = time.time() - t0b
    ctrl('B7-boucle-infinie', 'trop longtemps' in t, f'arrêtée en {dt:.1f} s : ' + t[:140])
    t = lancer_libre('public class Main {\n    public static void main(String[] args) {\n        String s = null;\n        System.out.println(s.length());\n    }\n}\n')
    ctrl('C4-exception', 'NullPointerException' in t and 'un objet vaut null' in t and 'Exception in thread' not in t, t[:200])
    t = lancer_libre('public class Main {\n    public static void main(String[] args) {\n        Velo v = new Velo("V-1");\n        System.out.println(v.getNumero() + " " + java.util.List.of(1, 2).size() + " " + "ab".repeat(2));\n    }\n}\nclass Velo {\n    private String numero;\n    Velo(String n) { numero = n; }\n    String getNumero() { return numero; }\n}\n')
    ctrl('C1-java11', 'V-1 2 abab' in t, t[:120])
    version = page.evaluate("""async () => {
        const r = await window.__jm.Java.executer([{nom:'V.java', code:'public class V { public static void main(String[] a){ System.out.println(System.getProperty(\"java.version\")); } }'}], 'V', '');
        return r.sortie; }""")
    ctrl('C1-version', str(version).startswith('11'), f'java.version = {version}')
    sw = page.evaluate("document.documentElement.scrollWidth")
    ctrl('B1-libre-375', sw <= 375, f'scrollWidth={sw}')

    # ---- Barre de symboles et indentation (simulation clavier)
    page.focus('.libre textarea.zone-code')
    page.evaluate("""() => { const ta = document.querySelector('.libre textarea.zone-code');
        ta.value = 'class A {'; ta.setSelectionRange(9, 9); ta.dispatchEvent(new Event('input', {bubbles:true})); }""")
    page.keyboard.press('Enter')
    v1 = page.evaluate("document.querySelector('.libre textarea.zone-code').value")
    barre_visible = page.evaluate("!document.getElementById('barreSymboles').hidden")
    page.click('#barreSymboles button[data-val=\";\"]')
    v2 = page.evaluate("document.querySelector('.libre textarea.zone-code').value")
    focus = page.evaluate("document.activeElement === document.querySelector('.libre textarea.zone-code')")
    page.keyboard.press('Enter')
    page.keyboard.type('}')
    v3 = page.evaluate("document.querySelector('.libre textarea.zone-code').value")
    ctrl('B4-indentation', v1 == 'class A {\n    ' and v3.endswith('\n}'), repr(v1) + ' / ' + repr(v3[-12:]))
    ctrl('B3-barre-symboles', barre_visible and v2.endswith(';') and focus, f'visible={barre_visible}, inséré={v2.endswith(";")}, focus gardé={focus}')
    page.screenshot(path=str(CAPT / '08-barre.png'))

    # ---- Prédiction (Ex 04)
    page.goto(URL + '#ex04')
    page.wait_for_selector('.prediction-zone')
    page.fill('.prediction-zone', '10\n25\nfalse\ntrue\n0false')
    page.click('[data-attente-java]')
    attendre(page, "document.querySelector('.zone-resultats').children.length > 0 && !document.querySelector('[data-attente-java]').classList.contains('occupe')", 120)
    t = page.inner_text('.zone-resultats')
    ctrl('A4-prediction', 'prédiction exacte' in t, t[:100])

    # ---- Réinitialisation avec confirmation
    page.goto(URL + '#ex01')
    page.wait_for_selector('[data-a="reinit"]')
    page.click('[data-a="reinit"]')
    dlg = page.evaluate("!!document.querySelector('.dialogue')")
    page.click('.dialogue .secondaire')
    val = page.evaluate("document.querySelector('.panneau textarea').value")
    ctrl('B9-reinit-confirmee', dlg and 'substring' in val, 'annuler garde le code')


def verifier_ui(page, ident, codes, effacer=False):
    if effacer:
        page.evaluate("(id) => localStorage.removeItem('jm1:code:' + id)", ident)
    page.goto(URL + '#aide')
    page.wait_for_selector('.aide-page')
    page.goto(URL + '#' + ident)
    page.wait_for_selector('.panneau textarea')
    for i, c in enumerate(codes):
        if c is not None:
            poser_code(page, i, c)
    t0 = time.time()
    d = cliquer_verifier(page)
    return page.inner_text('.zone-resultats'), time.time() - t0


def libre_ui(page, codes, entree=''):
    page.evaluate("([codes, entree]) => localStorage.setItem('jm1:libre', JSON.stringify({fichiers: codes.map(c => ({code: c})), entree, actif: 0}))", [codes, entree])
    page.goto(URL + '#aide')
    page.wait_for_selector('.aide-page')
    page.goto(URL + '#libre')
    page.wait_for_selector('.libre textarea.zone-code')
    t0 = time.time()
    page.click('.libre [data-attente-java]')
    attendre(page, "!document.querySelector('.libre [data-attente-java]').classList.contains('occupe') && document.querySelector('.zone-resultats').children.length > 0", 150)
    return page.inner_text('.zone-resultats'), time.time() - t0


def reactif(page):
    t0 = time.time()
    page.evaluate("1 + 1")
    return time.time() - t0 < 2


def ameliorations(page):
    data = lambda ident: page.evaluate("(id) => window.__jm.items.find(i => i.id === id)", ident)
    ex05, ex08, ex02 = data('ex05'), data('ex08'), data('ex02')
    sol = lambda ex, nom: next(f['code'] for f in ex['solution'] if f['nom'] == nom)
    # Boucles sans accolades / avec « ; »
    txt, dt = libre_ui(page, ['public class Main {\n    public static void main(String[] args) {\n        int i = 0;\n        while (i < 3); {\n            i++;\n        }\n        System.out.println("fin");\n    }\n}\n'])
    ctrl('M1-while-point-virgule', 'trop longtemps' in txt and reactif(page), f'{dt:.1f} s : ' + txt[:120])
    txt, dt = libre_ui(page, ['public class Main {\n    public static void main(String[] args) {\n        int i = 0;\n        while (i < 3) System.out.println(i);\n    }\n}\n'])
    premiere = txt.strip().split('\n')[0]
    ctrl('M2-sortie-sans-fin', ('trop' in premiere) and reactif(page) and len(txt) < 80000, f'{dt:.1f} s, {len(txt)} caractères, 1re ligne : {premiere[:120]}')
    txt, dt = libre_ui(page, ['package fr.gouv.finances.enfip.serie4;\n\npublic class Main {\n    public static void main(String[] args) {\n        System.out.println("ok avec package");\n    }\n}\n'])
    ctrl('M3-package', 'ok avec package' in txt, txt[:100])
    modele = page.evaluate("1")
    txt, dt = libre_ui(page, ['public class App {\n    public static void main(String[] args) {\n        Livre livre = new Livre("Dune");\n        System.out.println(livre.getTitre());\n    }\n}\n',
                              'public class Livre {\n    private String titre;\n    public Livre(String titre) { this.titre = titre; }\n    public String getTitre() { return titre; }\n}\n'])
    onglets = page.evaluate("[...document.querySelectorAll('.libre .fichiers [data-i]')].map(b => b.firstChild.textContent)")
    ctrl('M8-libre-deux-fichiers', 'Dune' in txt and onglets == ['App.java', 'Livre.java'], f'{onglets} : ' + txt[:80])
    # Messages ciblés
    app05 = sol(ex05, 'AppProgression.java')
    txt, _ = verifier_ui(page, 'ex05', [sol(ex05, 'Ticket.java'), app05.replace('new Ticket(film, salle)', 'Ticket(film, salle)')])
    ctrl('M4-oubli-new', 'new' in txt and 'créer un objet' in txt, txt[:200])
    txt, _ = verifier_ui(page, 'ex05', [sol(ex05, 'Ticket.java').replace('public Ticket(String film', 'public void Ticket(String film'), app05])
    ctrl('M7-constructeur-void', 'pas de type de retour' in txt, txt[:200])
    app02 = sol(ex02, 'AppRappels.java')
    txt, _ = verifier_ui(page, 'ex02', [app02.replace('texte.length()', 'texte.length')])
    ctrl('M5-length', 'length()' in txt and '_G' not in txt, txt[:200])
    app08 = sol(ex08, 'AppProgression.java')
    txt, _ = verifier_ui(page, 'ex08', [sol(ex08, 'Produit.java'), app08.replace('cle.getPrix() * 1.1', 'cle.getPrix * 1.1')])
    ctrl('M6-parentheses-methode', 'parenthèses' in txt, txt[:200])
    txt, _ = verifier_ui(page, 'ex08', [sol(ex08, 'Produit.java'), app08.replace('double prix = cle.getPrix();', 'double prix = cle.getprix();')])
    ctrl('M10-majuscules', 'majuscules comptent' in txt and 'getPrix' in txt, txt[:200])
    txt, _ = verifier_ui(page, 'ex08', [], effacer=True)
    ctrl('M9-exercice-vide', "rien écrit" in txt and 'ne compile pas' not in txt, txt[:120])
    boucle = app02.replace('for (int i = 0; i < texte.length(); i++) {', 'int i = 0;\n        while (i < texte.length()) {')
    txt, dt = verifier_ui(page, 'ex02', [boucle])
    ctrl('M11-boucle-dans-test', 'trop longtemps' in txt and 'Pas lancé' in txt and dt < 15 and reactif(page), f'{dt:.1f} s : ' + txt[:160].replace('\n', ' | '))
    # Notions : En bref + plusieurs exemples, exemple en deux fichiers exécuté
    page.goto(URL + '#notion-N2')
    page.wait_for_selector('.notion-page')
    n_ex = page.evaluate("document.querySelectorAll('.notion-page .exemple').length")
    bref = page.evaluate("!!document.querySelector('.en-bref')")
    page.click('.notion-page .exemple:nth-of-type(2) [data-attente-java]')
    attendre(page, "document.querySelectorAll('.notion-page .sortie').length > 0 && !document.querySelector('.notion-page .occupe')", 120)
    sortie = page.evaluate("(document.querySelector('.notion-page .sortie') || {}).innerText || ''")
    ctrl('M12-notions-exemples', bref and n_ex >= 3, f'En bref={bref}, {n_ex} exemples')
    ctrl('M13-exemple-deux-fichiers', 'Dune' in sortie and 'Fondation' in sortie, sortie.replace('\n', ' | ')[:120])
    # Retour à la ligne
    page.goto(URL + '#ex15')
    page.wait_for_selector('[data-pref="retour"]')
    page.click('[data-pref="retour"]')
    etat = page.evaluate("({body: document.body.classList.contains('retour-ligne'), gout: getComputedStyle(document.querySelector('.gouttiere')).display, wrap: document.querySelector('.zone-code').getAttribute('wrap')})")
    page.click('[data-pref="retour"]')
    ctrl('M14-retour-ligne', etat['body'] and etat['gout'] == 'none' and etat['wrap'] == 'soft', etat)
    fleche = page.evaluate("getComputedStyle(document.querySelector('details > summary'), '::before').content")
    ctrl('M15-fleches-details', '▸' in fleche, fleche)


def cours_ui(page):
    """Le menu des cours, la séparation des progressions, une série avec packages et le projet du cinéma."""
    page.goto(URL + '#liste')
    page.wait_for_selector('.liste')
    page.evaluate("""() => { localStorage.setItem('jm1:code:ex01', JSON.stringify({'AppRappels.java': '// travail de la série 4'}));
        const e = JSON.parse(localStorage.getItem('jm1:etat') || '{}'); e.ex01 = 'reussi'; localStorage.setItem('jm1:etat', JSON.stringify(e)); }""")
    page.goto(URL + '#cours')
    page.wait_for_selector('.cours-page')
    n = page.evaluate("document.querySelectorAll('.cours-page [data-c]').length")
    sw = page.evaluate("document.documentElement.scrollWidth")
    page.screenshot(path=str(CAPT / '30-cours.png'), full_page=True)
    ctrl('K1-menu-cours', n == 7 and sw <= 375, f'{n} cours proposés, largeur {sw}')
    page.click('[data-c="serie5"]')
    page.wait_for_selector('.liste .changer-cours')
    titre = page.inner_text('.changer-cours')
    marque = page.inner_text('#marqueCours')
    ctrl('K2-changer-cours', 'série 5' in titre.lower() and 'Série 5' in marque and page.evaluate('location.hash') == '#liste', f'{titre!r} / en-tête {marque!r}')
    # un exercice de la série 5 avec packages, par l'interface
    sol = page.evaluate("window.__jm.items.find(i => i.id === 'ex03').solution.map(f => f.code)")
    modif = page.evaluate("window.__jm.items.find(i => i.id === 'ex03').fichiers.map(f => f.modifiable)")
    page.goto(URL + '#s5:ex03')
    page.wait_for_selector('.panneau textarea')
    for i, (c, m) in enumerate(zip(sol, modif)):
        if m:
            poser_code(page, i, c)
    cliquer_verifier(page)
    txt = page.inner_text('.zone-resultats')
    ctrl('K3-serie5-packages', 'Bravo' in txt, txt[:160])
    s4 = page.evaluate("[localStorage.getItem('jm1:code:ex01'), JSON.parse(localStorage.getItem('jm1:etat')).ex01, Object.keys(JSON.parse(localStorage.getItem('jm1:s5/etat') || '{}'))]")
    ctrl('K4-progressions-separees', s4[0] and 'travail de la série 4' in s4[0] and s4[1] == 'reussi' and 'ex03' in s4[2], s4)
    # le projet du cinéma
    page.goto(URL + '#cinema:e01')
    page.wait_for_selector('.etape-page')
    page.click('[data-attente-java]')
    time.sleep(0.4)
    vide = page.inner_text('.zone-resultats')
    ctrl('K5-cinema-rien-ecrit', 'rien écrit' in vide and 'TODO étape 1' in vide, vide[:120])
    for _ in range(3):
        page.click('[data-a="aide"]')
        time.sleep(0.3)
        if page.query_selector('.dialogue'):
            page.click('.dialogue .principal')
            time.sleep(0.3)
    page.click('[data-ecrire]')
    time.sleep(0.3)
    page.click('.dialogue .principal')
    cliquer_verifier(page)
    txt = page.inner_text('.zone-resultats')
    sw = page.evaluate("document.documentElement.scrollWidth")
    page.screenshot(path=str(CAPT / '31-cinema-e01.png'), full_page=True)
    ctrl('K6-cinema-etape', 'Bravo' in txt and '2/2' in txt and sw <= 375, txt[:120] + f' / largeur {sw}')
    # écrire sous le TODO en le gardant (le geste naturel) : c'est du travail, pas « rien écrit »
    page.goto(URL + '#cinema:e02')
    page.wait_for_selector('.etape-page h1:has-text("Étape 2")')
    page.evaluate("""() => {
        const it = window.__jm.items.find(i => i.id === 'e02'), m = it.morceaux[0];
        const tas = [...document.querySelectorAll('.panneau textarea')];
        const ta = tas[[...document.querySelectorAll('.fichiers button')].findIndex(b => b.textContent.includes(m.nom))];
        ta.value = ta.value.replace(m.avant, m.avant + '        this.duree = duree;\\n        this.genre = genre;\\n');
        ta.dispatchEvent(new Event('input', {bubbles: true}));
    }""")
    cliquer_verifier(page)
    txt = page.inner_text('.zone-resultats')
    ctrl('K11-cinema-sous-le-todo', 'Bravo' in txt, txt[:120])
    # la touche « // » décommente les lignes à trous (étape 9)
    page.goto(URL + '#cinema:e09')
    page.wait_for_selector('.etape-page h1:has-text("Étape 9")')
    modele = page.inner_text('.consigne')
    page.evaluate("""() => {
        const i = [...document.querySelectorAll('.fichiers button')].findIndex(b => b.textContent.includes('Programme.java'));
        const ta = [...document.querySelectorAll('.panneau textarea')][i];
        const a = ta.value.indexOf('        // for (Film film'), b = ta.value.indexOf('        // }', a) + 13;
        ta.focus(); ta.setSelectionRange(a, b);
    }""")
    page.click('#barreSymboles button[data-val="C"]')
    v = page.evaluate("""() => { const i = [...document.querySelectorAll('.fichiers button')].findIndex(b => b.textContent.includes('Programme.java'));
        return [...document.querySelectorAll('.panneau textarea')][i].value; }""")
    ctrl('K12-touche-commentaire', '        for (Film film : ____) {' in v and '        // TODO étape 9' in v and 'contientPrenomCommencantPar(String debut)' in modele,
         'lignes décommentées, modèle affiché dans l\'étape')
    page.goto(URL + '#cinema:e05')
    page.wait_for_selector('.etape-page h1:has-text("Étape 5")')
    note = page.inner_text('.note-etapes') if page.query_selector('.note-etapes') else ''
    page.click('.note-etapes button')
    time.sleep(0.3)
    apres = page.inner_text('.note-etapes')
    page.click('[data-a="app"]')
    attendre(page, "!document.querySelector('[data-a=\"app\"]').classList.contains('occupe') && document.querySelector('.zone-resultats').children.length > 0", 180)
    sortie = page.inner_text('.zone-resultats')
    ctrl('K7-cinema-remplir-et-lancer', '3, 4' in note and 'remplis' in apres and 'Le Roi lion - 88 min - animation' in sortie, sortie[:200])
    # série 1, ex 2 : le code fourni est faux exprès ; « Vérifier » montre les erreurs tout de suite
    page.goto(URL + '#s1:ex02')
    page.wait_for_selector('.exercice-page h1:has-text("Ex 2 ")')
    page.wait_for_selector('.panneau textarea')
    cliquer_verifier(page)
    txt = page.inner_text('.zone-resultats')
    ctrl('K13-code-a-corriger', 'rien écrit' not in txt and ('erreur' in txt.lower() or 'ligne' in txt.lower()), txt[:120])
    # le switch à flèches (Java 14) est signalé
    page.goto(URL + '#s2:ex32')
    page.wait_for_selector('.exercice-page h1:has-text("Ex 32")')
    ctrl('K8-java14-signale', 'Java 14' in page.inner_text('.exercice-page'), page.inner_text('.note-etapes')[:100] if page.query_selector('.note-etapes') else '')
    # tout effacer dans le cinéma ne touche pas la série 4
    page.goto(URL + '#cinema:e01')
    page.wait_for_selector('.etape-page')
    page.goto(URL + '#liste')
    page.wait_for_selector('.liste')
    page.goto(URL + '#aide')
    page.wait_for_selector('.aide-page')
    page.click('[data-a="raz"]')
    page.click('.dialogue .principal')
    time.sleep(0.5)
    rest = page.evaluate("[Object.keys(localStorage).filter(k => k.startsWith('jm1:cinema/')).length, localStorage.getItem('jm1:code:ex01'), localStorage.getItem('jm1:s5/etat')]")
    ctrl('K9-effacer-un-seul-cours', rest[0] == 0 and rest[1] and rest[2], rest)
    # retour à la série 4 par un ancien lien
    page.goto(URL + '#ex01')
    page.wait_for_selector('.panneau textarea')
    v = page.evaluate("[window.__jm.cours.id, document.querySelector('.panneau textarea').value]")
    ctrl('K10-ancien-lien-serie4', v[0] == 'serie4' and 'travail de la série 4' in v[1], v[0])


def complet_cinema(page):
    a, b = [int(x) for x in PLAGE.split('-')] if PLAGE else (0, 99)
    res = page.evaluate("""async ([a, b]) => {
        const c = window.__jm.serie, J = window.__jm.Java, out = [];
        const etat = (n) => {
            const f = {};
            c.fichiers.forEach(x => { f[x.nom] = x.code; });
            for (const it of c.items) { if (it.num > n) break; for (const m of it.morceaux) f[m.nom] = f[m.nom].replace(m.avant, () => m.apres); }
            return Object.keys(f).map(nom => ({nom, code: f[nom]}));
        };
        const passe = (r) => r.etape === 'tests' && r.tests.length > 0 && r.tests.every(t => t.statut === 'OK');
        for (const it of c.items.slice(a, b + 1)) {
            const caches = c.caches.concat(it.tests_fichiers);
            const t0 = performance.now();
            const ap = await J.verifier(etat(it.num), it.tests_java, caches);
            const t1 = performance.now();
            const av = await J.verifier(etat(it.num - 1), it.tests_java, caches);
            out.push({id: it.id, sol_ok: passe(ap) && ap.tests.length === it.tests_noms.length, sk_echoue: !passe(av), er_echoue: null,
                      ms_solution: Math.round(t1 - t0), detail: passe(ap) ? '' : JSON.stringify(ap).slice(0, 400)});
        }
        return out;
    }""", [a, b])
    for r in res:
        print('   ', r['id'], 'corrigé OK' if r['sol_ok'] else 'CORRIGÉ KO', 'avant échoue' if r['sk_echoue'] else 'AVANT PASSE', r['ms_solution'], 'ms', r['detail'][:200], flush=True)
    rapport['complet'] = res
    ok = sum(1 for r in res if r['sol_ok'] and r['sk_echoue'])
    ctrl('A7-navigateur-cinema', ok == len(res), f'{ok}/{len(res)} étapes du cinéma vérifiées dans le navigateur')
    ms = sorted(r['ms_solution'] for r in res)
    rapport['mesures']['verifier_median_ms'] = ms[len(ms) // 2]
    rapport['mesures']['verifier_max_ms'] = ms[-1]


def complet(page):
    if COURS:
        page.evaluate("(id) => window.__jm.chargerCours(id)", COURS)
        if COURS == 'cinema':
            return complet_cinema(page)
    items = page.evaluate("window.__jm.items.filter(i => i.kind === 'exercice' && i.type === 'code' && !i.java_requis).map(i => i.id)")
    if PLAGE:
        a, b = [int(x) for x in PLAGE.split('-')]
        items = items[a:b + 1]
    res = []
    for ident in items:
        r = page.evaluate("""async (id) => {
            const ex = window.__jm.items.find(i => i.id === id);
            const J = window.__jm.Java;
            const f = (list) => list.map(x => ({nom: x.nom, code: x.code}));
            const t0 = performance.now();
            const sol = await J.verifier(f(ex.solution), ex.tests_java);
            const t1 = performance.now();
            const sk = await J.verifier(f(ex.fichiers), ex.tests_java);
            const same = JSON.stringify(ex.variante_erreur) === JSON.stringify(ex.solution);
            const er = same ? null : await J.verifier(f(ex.variante_erreur), ex.tests_java);
            const passe = (r) => r.etape === 'tests' && r.tests.length > 0 && r.tests.every(t => t.statut === 'OK');
            if (ex.variante_erreur2) { const e2 = await J.verifier(f(ex.variante_erreur2), ex.tests_java); if (passe(e2)) return {id, sol_ok: false, sk_echoue: true, er_echoue: false, ms_solution: 0, detail: 'variante 2 passe'}; }
            return {id, sol_ok: passe(sol) && sol.tests.length === ex.tests_noms.length, sk_echoue: !passe(sk),
                    er_echoue: er === null ? null : !passe(er), ms_solution: Math.round(t1 - t0),
                    detail: passe(sol) ? '' : JSON.stringify(sol).slice(0, 400)};
        }""", ident)
        res.append(r)
        print('   ', r['id'], 'solution OK' if r['sol_ok'] else 'SOLUTION KO', 'squelette échoue' if r['sk_echoue'] else 'SQUELETTE PASSE', r['er_echoue'], r['ms_solution'], 'ms', r['detail'][:200], flush=True)
    rapport['complet'] = res
    ok = sum(1 for r in res if r['sol_ok'] and r['sk_echoue'] and r['er_echoue'] is not False)
    ctrl('A7-navigateur', ok == len(res), f'{ok}/{len(res)} exercices à code vérifiés dans le navigateur (solution passe, squelette et erreur échouent)')
    ms = sorted(r['ms_solution'] for r in res)
    rapport['mesures']['verifier_median_ms'] = ms[len(ms) // 2]
    rapport['mesures']['verifier_max_ms'] = ms[-1]


def main():
    with sync_playwright() as p:
        if MOTEUR == 'webkit':
            navigateur = p.webkit.launch(proxy={'server': os.environ.get('HTTPS_PROXY', 'http://127.0.0.1:3128'), 'bypass': 'localhost,127.0.0.1'})
            ctx = navigateur.new_context(viewport={'width': 375, 'height': 740}, device_scale_factor=2, is_mobile=True, has_touch=True, ignore_https_errors=False)
        else:
            navigateur = p.chromium.launch(executable_path='/usr/bin/google-chrome', headless=True,
                                           proxy={'server': os.environ.get('HTTPS_PROXY', 'http://127.0.0.1:3128'), 'bypass': 'localhost,127.0.0.1'})
            ctx = navigateur.new_context(viewport={'width': 375, 'height': 740}, device_scale_factor=2, is_mobile=True, has_touch=True)
        page = ctx.new_page()
        erreurs_js = []
        page.on('pageerror', lambda e: erreurs_js.append(str(e)))
        t0 = time.time()
        page.goto(URL)
        if SEULEMENT_COURS:
            page.wait_for_selector('.dialogue', timeout=30000)
            page.click('.dialogue .principal')
            attendre(page, "document.querySelector('#javaState').classList.contains('pret')", 300)
            cours_ui(page)
        elif SANS_BASE:
            page.wait_for_selector('.dialogue', timeout=30000)
            page.click('.dialogue .principal')
            attendre(page, "document.querySelector('#javaState').classList.contains('pret')", 300)
            rapport['mesures']['preparation_java_s'] = round(time.time() - t0, 1)
        else:
            base(page, t0)
            ameliorations(page)
            cours_ui(page)
        if COMPLET:
            complet(page)
        ctrl('C-erreurs-js', not erreurs_js, erreurs_js[:3])
        navigateur.close()
    suffixe = ('-' + COURS if COURS else '') + ('-cours' if SEULEMENT_COURS else '') + ('-complet' if COMPLET else '') + ('-' + PLAGE if PLAGE else '') + ('-' + MOTEUR if MOTEUR != 'chromium' else '')
    nom = 'rapport-navigateur' + suffixe + '.json'
    (ROOT / 'tools' / nom).write_text(json.dumps(rapport, ensure_ascii=False, indent=1), encoding='utf-8')
    ko = [c for c in rapport['controles'] if not c['ok']]
    print(f"\n{len(rapport['controles']) - len(ko)}/{len(rapport['controles'])} contrôles OK ; mesures : {rapport['mesures']}")


if __name__ == '__main__':
    main()
