"""Vérifie le projet « Le cinéma » avec le JDK local (javac --release 11) et la bibliothèque de l'app (jm.JUnit) :
- étape n, projet à l'étape n-1 : les tests de l'étape n échouent (il y a bien quelque chose à faire) ;
- étape n, projet à l'étape n : tous ses tests passent ;
- le corrigé de l'étape n, appliqué comme dans l'app (remplacer « avant » par « après »), donne le projet à l'étape n ;
- App se lance à chaque étape.
Écrit tools/rapport-cinema.json.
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
DATA = ROOT / 'data' / 'cinema.json'
ENV = {k: v for k, v in os.environ.items() if k not in ('JAVA_TOOL_OPTIONS', '_JAVA_OPTIONS')}
LIB = Path(tempfile.mkdtemp(prefix='veriflib'))


def run(cmd, cwd=None, timeout=120):
    r = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, timeout=timeout, env=ENV)
    return r.returncode, r.stdout, r.stderr


def build_lib():
    src = ROOT / 'java'
    c, out, err = run(['javac', '--release', '11', '-encoding', 'UTF-8', '-nowarn', '-d', str(LIB)] +
                      [str(p) for p in src.glob('*.java')] + [str(p) for p in (src / 'junit').glob('*.java')])
    assert c == 0, err


def compiler_et_lancer(fichiers, classe, args=()):
    d = Path(tempfile.mkdtemp(prefix='cine_'))
    try:
        noms = []
        for f in fichiers:
            p = d / 'src' / f['nom']
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_text(f['code'], encoding='utf-8')
            noms.append(str(p))
        c, out, err = run(['javac', '--release', '11', '-encoding', 'UTF-8', '-nowarn', '-cp', str(LIB), '-d', str(d / 'out')] + noms)
        if c != 0:
            return {'compile': False, 'erreurs': (out + err)[:1500]}
        c, out, err = run(['java', '-Dfile.encoding=UTF-8', '-cp', f'{d / "out"}:{LIB}', classe] + list(args))
        return {'compile': True, 'code': c, 'sortie': out, 'stderr': err[-800:]}
    finally:
        shutil.rmtree(d, ignore_errors=True)


def resultats(sortie):
    t = []
    for l in sortie.split('\n'):
        if l.startswith('@@R\t'):
            p = (l.split('\t') + ['', '', ''])[:4]
            if p[1] in ('OK', 'KO'):
                t.append({'statut': p[1], 'nom': p[2], 'message': p[3]})
    return t


def etat(cours, n):
    """Le projet à l'étape n, construit comme dans l'app : départ + corrigés des étapes 1..n."""
    fichiers = {f['nom']: f['code'] for f in cours['fichiers']}
    manquants = []
    for it in cours['items']:
        if it['num'] > n:
            break
        for m in it['morceaux']:
            if fichiers[m['nom']].count(m['avant']) != 1:
                manquants.append((it['num'], m['nom']))
                continue
            fichiers[m['nom']] = fichiers[m['nom']].replace(m['avant'], m['apres'])
    return fichiers, manquants


def verifier_etape(cours, it):
    n = it['num']
    pq = cours['package']
    rep = {'id': it['id'], 'titre': it['titre']}
    for cle, k in (('avant', n - 1), ('apres', n)):
        f, manquants = etat(cours, k)
        if manquants:
            rep['corrige_inapplicable'] = manquants
        fs = [{'nom': nom, 'code': code} for nom, code in f.items()] + cours['caches'] + it['tests_fichiers'] + \
             [{'nom': 'Tests.java', 'code': it['tests_java']}]
        r = compiler_et_lancer(fs, pq + '.Tests', ['/tmp/jm-cine-rien'])
        if not r['compile']:
            rep[cle] = {'compile': False, 'erreurs': r['erreurs'][:600]}
            continue
        t = resultats(r['sortie'])
        rep[cle] = {'compile': True, 'ok': sum(x['statut'] == 'OK' for x in t), 'total': len(t),
                    'ko': [x for x in t if x['statut'] == 'KO'][:3]}
        if cle == 'apres':
            app = compiler_et_lancer([{'nom': nom, 'code': code} for nom, code in f.items()], pq + '.App')
            rep['app'] = {'code': app.get('code'), 'sortie': (app.get('sortie') or '')[-400:]}
    av, ap = rep['avant'], rep['apres']
    rep['etape_a_faire'] = (not av['compile']) or av['ok'] < av['total']
    rep['corrige_passe'] = ap['compile'] and ap['total'] == len(it['tests_noms']) and ap['ok'] == ap['total']
    rep['app_tourne'] = rep.get('app', {}).get('code') == 0
    rep['ok'] = bool(rep['etape_a_faire'] and rep['corrige_passe'] and rep['app_tourne'] and 'corrige_inapplicable' not in rep)
    return rep


def main():
    build_lib()
    cours = json.loads(DATA.read_text(encoding='utf-8'))
    # le départ compile et App se lance
    depart = compiler_et_lancer(cours['fichiers'], cours['package'] + '.App')
    fin, manquants = etat(cours, 23)
    sol = {f['nom']: f['code'] for f in cours['solution_finale']}
    with ThreadPoolExecutor(max_workers=6) as pool:
        reps = list(pool.map(lambda it: verifier_etape(cours, it), cours['items']))
    rapport = {'depart_compile': depart.get('compile'), 'depart_app': depart.get('code'),
               'corriges_donnent_la_solution': fin == sol and not manquants, 'etapes': reps}
    (ROOT / 'tools' / 'rapport-cinema.json').write_text(json.dumps(rapport, ensure_ascii=False, indent=1), encoding='utf-8')
    print('départ compile :', depart.get('compile'), '; App au départ :', depart.get('code'),
          '; corrigés = solution finale :', rapport['corriges_donnent_la_solution'])
    print(f"étapes OK : {sum(r['ok'] for r in reps)}/{len(reps)}")
    for r in reps:
        if not r['ok']:
            print('  KO', r['id'], r['titre'], {k: r.get(k) for k in ('etape_a_faire', 'corrige_passe', 'app_tourne', 'corrige_inapplicable')},
                  str(r.get('apres'))[:400])


if __name__ == '__main__':
    main()
