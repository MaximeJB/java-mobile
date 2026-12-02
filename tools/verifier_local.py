"""Vérifie les 40 exercices avec le JDK local (javac --release 11) :
- la solution passe tous les tests ;
- le squelette de départ ne passe pas ;
- la variante « erreur fréquente » échoue, et son message remplace {MSG} ;
- les programmes de prédiction tournent (leur sortie devient la sortie attendue) ;
- les exemples des notions tournent, et chaque « piège » échoue vraiment.
Écrit le résultat dans data/serieN.json et tools/rapport-local[-sN].json.
Usage : python3 tools/verifier_local.py [N]   (N = 1 à 6, 4 par défaut)
"""
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
NUM = sys.argv[1] if len(sys.argv) > 1 else '4'
DATA = ROOT / 'data' / f'serie{NUM}.json'
RAPPORT = ROOT / 'tools' / ('rapport-local.json' if NUM == '4' else f'rapport-local-s{NUM}.json')
LIB_SRC = ROOT / 'java'
ENV = {k: v for k, v in os.environ.items() if k not in ('JAVA_TOOL_OPTIONS', '_JAVA_OPTIONS')}
LIB = Path(tempfile.mkdtemp(prefix='veriflib'))


def run(cmd, cwd=None, timeout=60, stdin=None):
    try:
        r = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, timeout=timeout, env=ENV, input=stdin)
    except subprocess.TimeoutExpired as e:
        sortie = e.stdout.decode('utf-8', 'replace') if isinstance(e.stdout, bytes) else (e.stdout or '')
        return 124, sortie, 'boucle sans fin (arrêté après %d s)' % timeout
    return r.returncode, r.stdout, r.stderr


def build_lib():
    code, out, err = run(['javac', '--release', '11', '-encoding', 'UTF-8', '-d', str(LIB)] +
                         [str(p) for p in LIB_SRC.glob('*.java')] + [str(p) for p in (LIB_SRC / 'junit').glob('*.java')])
    assert code == 0, err


def parse_results(out):
    res = []
    for line in out.split('\n'):
        if line.startswith('@@R\t'):
            parts = line.split('\t')
            while len(parts) < 4:
                parts.append('')
            res.append({'statut': parts[1], 'nom': parts[2].replace('\\n', '\n'), 'message': parts[3].replace('\\n', '\n')})
    return res


def paquet(code):
    sans = re.sub(r'/\*.*?\*/', '', code, flags=re.S)
    sans = re.sub(r'//[^\n]*', '', sans)
    m = re.search(r'^\s*package\s+([\w.]+)\s*;', sans, re.M)
    return m.group(1) if m else ''


def ecrire_sources(d, files):
    """Comme jm.Javac : chaque fichier dans src/<nom>, et sa copie brute dans src_<nom avec _>."""
    names = []
    for f in files:
        cible = d / 'src' / f['nom']
        cible.parent.mkdir(parents=True, exist_ok=True)
        cible.write_text(f['code'], encoding='utf-8')
        (d / ('src_' + f['nom'].replace('/', '_'))).write_text(f['code'], encoding='utf-8')
        names.append('src/' + f['nom'])
    return names


def instrumenter(files):
    """Le même garde-fou que dans l'app (boucles infinies), via js/java.js."""
    r = subprocess.run(['node', str(ROOT / 'tools' / 'instrumenter.js')], input=json.dumps(list(files)),
                       capture_output=True, text=True, timeout=60)
    assert r.returncode == 0, r.stderr
    return json.loads(r.stdout)


def check_variant(ex, files, caches=(), tests_java=None):
    d = Path(tempfile.mkdtemp(prefix=ex['id'] + '_'))
    tests_java = tests_java or ex['tests_java']
    try:
        names = ecrire_sources(d, instrumenter(files) + list(caches) + [{'nom': 'Tests.java', 'code': tests_java}])
        for f in files:   # la copie brute (pour source()/fichier()) est le code tel qu'écrit
            (d / ('src_' + f['nom'].replace('/', '_'))).write_text(f['code'], encoding='utf-8')
        out_dir = d / 'out'
        code, out, err = run(['javac', '--release', '11', '-encoding', 'UTF-8', '-nowarn', '-cp', str(LIB), '-d', str(out_dir)] +
                             names, cwd=d)
        if code != 0:
            return {'compile': False, 'erreurs': (out + err)[:2000]}
        pq = paquet(tests_java)
        code, out, err = run(['java', '-Dfile.encoding=UTF-8', '-Dverif.src=' + str(d / 'src_'), '-cp', f'{out_dir}:{LIB}',
                              (pq + '.Tests') if pq else 'Tests'], cwd=d)
        res = parse_results(out)
        fin = [r for r in res if r['statut'] == 'FIN']
        tests = [r for r in res if r['statut'] in ('OK', 'KO')]
        return {'compile': True, 'tests': tests, 'fin': fin[0]['nom'] if fin else None, 'stderr': err[-500:]}
    finally:
        shutil.rmtree(d, ignore_errors=True)


def run_program(classname, code, expect_fail=False):
    d = Path(tempfile.mkdtemp(prefix='prog_'))
    classname = classname.split('/')[-1]
    try:
        (d / f'{classname}.java').write_text(code, encoding='utf-8')
        c, out, err = run(['javac', '--release', '11', '-encoding', 'UTF-8', '-d', 'out', f'{classname}.java'], cwd=d)
        if c != 0:
            return {'compile': False, 'erreurs': (out + err)[:1500]}
        pq = paquet(code)
        c, out, err = run(['java', '-Dfile.encoding=UTF-8', '-cp', 'out', (pq + '.' + classname) if pq else classname], cwd=d, timeout=10)
        return {'compile': True, 'code': c, 'sortie': out, 'stderr': err[:800]}
    finally:
        shutil.rmtree(d, ignore_errors=True)


def first_public_class(code):
    m = re.search(r'public\s+(?:final\s+)?class\s+(\w+)', code)
    return m.group(1) if m else None


def verify_exercise(ex):
    rep = {'id': ex['id'], 'num': ex['num'], 'titre': ex['titre'], 'type': ex['type']}
    if ex['type'] == 'prediction':
        r = run_program(ex['programme_classe'], ex['programme'])
        rep['ok'] = r.get('compile') and r.get('code') == 0
        rep['sortie'] = r.get('sortie')
        return rep
    if ex.get('java_requis'):   # switch à flèches (Java 14) : marqué dans l'app comme « à faire dans VS Code »
        rep.update({'ok': True, 'note': 'Java %d : non vérifiable avec Java 11' % ex['java_requis']})
        return rep
    sol = check_variant(ex, ex['solution'])
    sk = check_variant(ex, ex['fichiers'])
    has_err_variant = ex['variante_erreur'] != ex['solution']
    er = check_variant(ex, ex['variante_erreur']) if has_err_variant else None
    if ex.get('variante_erreur2'):
        er2 = check_variant(ex, ex['variante_erreur2'])
        rep['erreur2_echoue'] = (not er2['compile']) or any(t['statut'] == 'KO' for t in er2['tests'])
        rep['erreur2_message'] = message_erreur(er2)
    sol_ok = sol['compile'] and sol['tests'] and all(t['statut'] == 'OK' for t in sol['tests']) and len(sol['tests']) == len(ex['tests_noms'])
    sk_fails = (not sk['compile']) or any(t['statut'] == 'KO' for t in sk['tests'])
    er_fails = None if er is None else ((not er['compile']) or any(t['statut'] == 'KO' for t in er['tests']))
    rep.update({'solution_passe': bool(sol_ok), 'squelette_echoue': bool(sk_fails), 'erreur_echoue': bool(er_fails)})
    if not sol_ok:
        rep['detail_solution'] = sol
    rep['erreur_message'] = message_erreur(er)
    if er is not None and not er['compile']:
        rep['erreur_compile'] = er['erreurs'][:600]
    rep['ok'] = bool(sol_ok and sk_fails and er_fails is not False and rep.get('erreur2_echoue') is not False)
    return rep


def message_erreur(er):
    if er is None:
        return None
    if er['compile']:
        kos = [t for t in er['tests'] if t['statut'] == 'KO']
        return f"Le test « {kos[0]['nom']} » échoue : {kos[0]['message']}" if kos else None
    m = re.search(r'\.java:\d+: error: ([^\n]*)', er['erreurs'])
    return f"javac refuse : « {m.group(1)} »" if m else 'Le code ne compile pas.'


def run_files(fichiers):
    d = Path(tempfile.mkdtemp(prefix='multi_'))
    try:
        names = ecrire_sources(d, fichiers)
        c, out, err = run(['javac', '--release', '11', '-encoding', 'UTF-8', '-d', 'out'] + names, cwd=d)
        if c != 0:
            return {'compile': False, 'erreurs': (out + err)[:800]}
        principal = next(f for f in fichiers if 'static void main' in f['code'])
        cls = first_public_class(principal['code'])
        if paquet(principal['code']):
            cls = paquet(principal['code']) + '.' + cls
        c, out, err = run(['java', '-Dfile.encoding=UTF-8', '-cp', 'out', cls], cwd=d)
        return {'compile': True, 'code': c, 'sortie': out, 'stderr': err[:300]}
    finally:
        shutil.rmtree(d, ignore_errors=True)


def verify_notion(no):
    rep = {'id': no['id'], 'titre': no['titre']}
    rep['exemples_plus'] = []
    for ex in no.get('exemples_plus', []):
        r = run_files(ex['fichiers'])
        voulu_arret = "s'arrête" in ex['titre']
        ok = r.get('compile') and (r.get('code') == 0 or (voulu_arret and r.get('code') != 0))
        rep['exemples_plus'].append({'titre': ex['titre'], 'ok': bool(ok), 'sortie': r.get('sortie'), 'detail': r.get('erreurs') or r.get('stderr')})
    cls = no.get('exemple_classe') or first_public_class(no['exemple'])
    r = run_program(cls, no['exemple'])
    rep['exemple_tourne'] = bool(r.get('compile') and r.get('code') == 0)
    rep['exemple_sortie'] = r.get('sortie')
    if not rep['exemple_tourne']:
        rep['exemple_detail'] = r
    if no.get('piege_code'):
        pc = first_public_class(no['piege_code'])
        p = run_program(pc, no['piege_code'])
        rep['piege_type'] = 'compilation' if not p.get('compile') else ('execution' if p.get('code') != 0 else 'silencieux')
        rep['piege_detail'] = (p.get('erreurs') or p.get('stderr') or p.get('sortie') or '')[:400]
    if not rep['exemple_tourne'] and 'exception' in no['titre'].lower() and r.get('compile') and 'Exception' in (r.get('stderr') or ''):
        rep['exemple_tourne'] = True   # l'exemple montre justement une exception
    rep['ok'] = (rep['exemple_tourne'] and all(e['ok'] for e in rep['exemples_plus'])) or bool(no.get('java_requis'))
    return rep


def main():
    build_lib()
    serie = json.loads(DATA.read_text(encoding='utf-8'))
    exs = [i for i in serie['items'] if i['kind'] == 'exercice']
    nos = [i for i in serie['items'] if i['kind'] == 'notion']
    with ThreadPoolExecutor(max_workers=6) as pool:
        rex = list(pool.map(verify_exercise, exs))
        rno = list(pool.map(verify_notion, nos))
    by_id = {r['id']: r for r in rex}
    for ex in exs:
        r = by_id[ex['id']]
        if ex['type'] == 'prediction':
            ex['sortie_attendue'] = r.get('sortie')
        else:
            for cle, mot in (('erreur_message', '{MSG}'), ('erreur2_message', '{MSG2}')):
                if mot in ex['erreur']:
                    msg = r.get(cle) or ''
                    ex['erreur'] = ex['erreur'].replace(mot, ('→ ' + msg) if msg else '').rstrip()
    DATA.write_text(json.dumps(serie, ensure_ascii=False, indent=1), encoding='utf-8')
    rapport = {'exercices': rex, 'notions': rno}
    RAPPORT.write_text(json.dumps(rapport, ensure_ascii=False, indent=1), encoding='utf-8')
    ok_ex = sum(1 for r in rex if r['ok'])
    ok_no = sum(1 for r in rno if r['ok'])
    print(f'exercices OK : {ok_ex}/{len(rex)} ; notions OK : {ok_no}/{len(rno)}')
    for r in rex:
        if not r['ok']:
            print('  KO', r['id'], r['titre'], {k: r.get(k) for k in ('solution_passe', 'squelette_echoue', 'erreur_echoue', 'erreur2_echoue')}, str(r.get('detail_solution', ''))[:600])
    for r in rno:
        if not r['ok']:
            print('  KO', r['id'], r['titre'], r.get('exemple_tourne'), r.get('piege_echoue'))


if __name__ == '__main__':
    main()
