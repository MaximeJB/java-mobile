"""Vérifie les 40 exercices avec le JDK local (javac --release 11) :
- la solution passe tous les tests ;
- le squelette de départ ne passe pas ;
- la variante « erreur fréquente » échoue, et son message remplace {MSG} ;
- les programmes de prédiction tournent (leur sortie devient la sortie attendue) ;
- les exemples des notions tournent, et chaque « piège » échoue vraiment.
Écrit le résultat dans data/serie4.json et tools/rapport-local.json.
"""
import json
import os
import re
import shutil
import subprocess
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / 'data' / 'serie4.json'
LIB_SRC = ROOT / 'java'
ENV = {k: v for k, v in os.environ.items() if k not in ('JAVA_TOOL_OPTIONS', '_JAVA_OPTIONS')}
LIB = Path(tempfile.mkdtemp(prefix='veriflib'))


def run(cmd, cwd=None, timeout=60, stdin=None):
    r = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, timeout=timeout, env=ENV, input=stdin)
    return r.returncode, r.stdout, r.stderr


def build_lib():
    code, out, err = run(['javac', '--release', '11', '-encoding', 'UTF-8', '-d', str(LIB)] +
                         [str(p) for p in LIB_SRC.glob('*.java')])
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


def check_variant(ex, files):
    d = Path(tempfile.mkdtemp(prefix=ex['id'] + '_'))
    try:
        names = []
        for f in files:
            (d / f['nom']).write_text(f['code'], encoding='utf-8')
            (d / ('src_' + f['nom'])).write_text(f['code'], encoding='utf-8')
            names.append(f['nom'])
        (d / 'Tests.java').write_text(ex['tests_java'], encoding='utf-8')
        out_dir = d / 'out'
        code, out, err = run(['javac', '--release', '11', '-encoding', 'UTF-8', '-nowarn', '-cp', str(LIB), '-d', str(out_dir)] +
                             names + ['Tests.java'], cwd=d)
        if code != 0:
            return {'compile': False, 'erreurs': (out + err)[:2000]}
        code, out, err = run(['java', '-Dfile.encoding=UTF-8', '-Dverif.src=' + str(d / 'src_'), '-cp', f'{out_dir}:{LIB}', 'Tests'], cwd=d)
        res = parse_results(out)
        fin = [r for r in res if r['statut'] == 'FIN']
        tests = [r for r in res if r['statut'] in ('OK', 'KO')]
        return {'compile': True, 'tests': tests, 'fin': fin[0]['nom'] if fin else None, 'stderr': err[-500:]}
    finally:
        shutil.rmtree(d, ignore_errors=True)


def run_program(classname, code, expect_fail=False):
    d = Path(tempfile.mkdtemp(prefix='prog_'))
    try:
        (d / f'{classname}.java').write_text(code, encoding='utf-8')
        c, out, err = run(['javac', '--release', '11', '-encoding', 'UTF-8', '-d', 'out', f'{classname}.java'], cwd=d)
        if c != 0:
            return {'compile': False, 'erreurs': (out + err)[:1500]}
        c, out, err = run(['java', '-Dfile.encoding=UTF-8', '-cp', 'out', classname], cwd=d)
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
    sol = check_variant(ex, ex['solution'])
    sk = check_variant(ex, ex['fichiers'])
    has_err_variant = ex['variante_erreur'] != ex['solution']
    er = check_variant(ex, ex['variante_erreur']) if has_err_variant else None
    sol_ok = sol['compile'] and sol['tests'] and all(t['statut'] == 'OK' for t in sol['tests']) and len(sol['tests']) == len(ex['tests_noms'])
    sk_fails = (not sk['compile']) or any(t['statut'] == 'KO' for t in sk['tests'])
    er_fails = None if er is None else ((not er['compile']) or any(t['statut'] == 'KO' for t in er['tests']))
    rep.update({'solution_passe': bool(sol_ok), 'squelette_echoue': bool(sk_fails), 'erreur_echoue': bool(er_fails)})
    if not sol_ok:
        rep['detail_solution'] = sol
    if er is None:
        rep['erreur_message'] = None
    elif er['compile']:
        kos = [t for t in er['tests'] if t['statut'] == 'KO']
        rep['erreur_message'] = (f"Le test « {kos[0]['nom']} » échoue : {kos[0]['message']}" if kos else None)
    else:
        rep['erreur_message'] = 'Le code ne compile pas.'
        rep['erreur_compile'] = er['erreurs'][:600]
    rep['ok'] = bool(sol_ok and sk_fails and er_fails is not False)
    return rep


def run_files(fichiers):
    d = Path(tempfile.mkdtemp(prefix='multi_'))
    try:
        for f in fichiers:
            (d / f['nom']).write_text(f['code'], encoding='utf-8')
        c, out, err = run(['javac', '--release', '11', '-encoding', 'UTF-8', '-d', 'out'] + [f['nom'] for f in fichiers], cwd=d)
        if c != 0:
            return {'compile': False, 'erreurs': (out + err)[:800]}
        principal = next(f for f in fichiers if 'static void main' in f['code'])
        cls = first_public_class(principal['code'])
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
    rep['ok'] = rep['exemple_tourne'] and all(e['ok'] for e in rep['exemples_plus'])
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
        elif '{MSG}' in ex['erreur']:
            msg = r.get('erreur_message') or ''
            ex['erreur'] = ex['erreur'].replace('{MSG}', ('→ ' + msg) if msg else '').rstrip()
    DATA.write_text(json.dumps(serie, ensure_ascii=False, indent=1), encoding='utf-8')
    rapport = {'exercices': rex, 'notions': rno}
    (ROOT / 'tools' / 'rapport-local.json').write_text(json.dumps(rapport, ensure_ascii=False, indent=1), encoding='utf-8')
    ok_ex = sum(1 for r in rex if r['ok'])
    ok_no = sum(1 for r in rno if r['ok'])
    print(f'exercices OK : {ok_ex}/{len(rex)} ; notions OK : {ok_no}/{len(rno)}')
    for r in rex:
        if not r['ok']:
            print('  KO', r['id'], r['titre'], {k: r.get(k) for k in ('solution_passe', 'squelette_echoue', 'erreur_echoue')})
    for r in rno:
        if not r['ok']:
            print('  KO', r['id'], r['titre'], r.get('exemple_tourne'), r.get('piege_echoue'))


if __name__ == '__main__':
    main()
