"""Convertit la source d'une série (format @@EX / @@NOTION) en data/serieN.json pour l'app.

Usage : python3 tools/build_serie.py N   (N = 1 à 6)
"""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
import sys
NUM = sys.argv[1] if len(sys.argv) > 1 else '4'
SRC = ROOT / 'tools' / f'serie{NUM}-source.txt'
OUT = ROOT / 'data' / f'serie{NUM}.json'


def split_blocks(text):
    return [b for b in re.split(r'\n(?=@@)', text) if b.strip()]


def parse_block(block):
    lines = block.split('\n')
    header = lines[0]
    fields, sections, order = {}, {}, []
    cur = None
    for line in lines[1:]:
        m = re.match(r'^>>(\w+(?: [\w/]+)?)\s*$', line)
        if m:
            cur = m.group(1)
            sections[cur] = []
            order.append(cur)
            continue
        if cur is None:
            fm = re.match(r'^(\w+):\s*(.*)$', line)
            if fm:
                fields[fm.group(1)] = fm.group(2).strip()
            continue
        sections[cur].append(line)
    sections = {k: '\n'.join(v).rstrip('\n') for k, v in sections.items()}
    return header, fields, sections


def strip_package(code):
    code = re.sub(r'^package [\w.]+;\n\n?', '', code)
    code = re.sub(r'^import fr\.gouv[^\n]*\n', '', code, flags=re.M)
    return code.strip('\n') + '\n'


def indent(code, n=8):
    pad = ' ' * n
    return '\n'.join(pad + l if l.strip() else '' for l in code.split('\n'))


FLECHE = re.compile(r'\bcase\s[^:\n]*->|\bdefault\s*->')


def sans_bloc_de_texte(code):
    # Remplace chaque bloc de texte (entre trois guillemets) par la chaîne classique qui a le même contenu (Java 11).
    def conv(m):
        lignes = m.group(1).split('\n')
        fin_seule = lignes[-1].strip() == ''
        pleines = [l for l in lignes if l.strip()] + ([lignes[-1]] if fin_seule else [])
        retrait = min(len(l) - len(l.lstrip(' ')) for l in pleines)
        corps = [l[retrait:].rstrip() for l in (lignes[:-1] if fin_seule else lignes)]
        texte = '\n'.join(corps) + ('\n' if fin_seule else '')
        return '"' + texte.replace('\\', '\\\\').replace('"', '\\"').replace('\n', '\\n') + '"'
    return re.sub(r'"""[ \t]*\n(.*?)"""', conv, code, flags=re.S)


def java_requis(code):
    """(version, raison) si le code a besoin d'un Java plus récent que Java 11 (celui de l'app)."""
    if '"""' in code:
        return 15, 'Les blocs de texte (entre trois guillemets """)'
    if FLECHE.search(code):
        return 14, 'Le switch à flèches (case 1 -> …)'
    return None
PKG = None  # package des séries 5 et 6 (les classes y sont rangées dans des sous-packages)


def app_source(app, signature, body_parts, imports=()):
    body = '\n'.join(p for p in body_parts if p is not None)
    tete = ''
    if PKG:
        tete += f'package {PKG};\n\n'
    if imports:
        tete += ''.join(f'import {i};\n' for i in imports) + '\n'
    return f'{tete}public class {app} {{\n\n    {signature} {{\n{body}\n    }}\n}}\n'


def adapt_text(t):
    """Adapte les consignes écrites pour VS Code et le terminal à l'app."""
    if not t:
        return t
    t = re.sub(r" Puis lance-le avec `java [^`]+` et compare\.",
               " Puis appuie sur « Vérifier » : l'app lance le programme et compare ligne par ligne.", t)
    t = re.sub(r" Puis lance-le, depuis le dossier de la série, avec `java [^`]+`, et compare\.",
               " Puis appuie sur « Vérifier » : l'app lance le programme et compare ligne par ligne.", t)
    t = t.replace("Ce fichier est rangé dans `exemples/demo/`, d'où `java exemples/demo/PackageDemo.java`.",
                  "Sur ton ordinateur, ce fichier est rangé dans `exemples/demo/` : un dossier par morceau du nom du package.")
    t = re.sub(r"\n- Tu peux aussi lancer ton programme seul[^\n]*", "\n- Tu peux aussi copier ta classe dans « Code libre » et l'exécuter seule.", t)
    t = t.replace("VS Code (et `./tester.sh`) affiche {PIEGE}", "VS Code affiche {PIEGE}")
    t = t.replace("VS Code affiche l'avertissement {PIEGE}",
                  "VS Code affiche un avertissement (javac, dans cette app, compile sans rien dire : le programme se lance quand même)")
    t = t.replace("fait afficher à VS Code {PIEGE}",
                  "fait refuser le code au compilateur (appuie sur « Essayer le piège » pour voir son message)")
    t = re.sub(r"`\./tester\.sh Ex\d+` affiche : \{MSG", "« Vérifier » affiche : {MSG", t)
    t = re.sub(r"Lance `\./tester\.sh Ex\d+`, lis", "Appuie sur « Vérifier », lis", t)
    t = t.replace("il faut l'interrompre avec `Ctrl+C`.",
                  "dans un terminal, il faut l'interrompre avec `Ctrl+C` ; dans cette app, le garde-fou l'arrête au bout de quelques secondes.")
    t = t.replace("`./tester.sh`, lui, arrête un test au bout de 5 secondes, avec le message `timed out after 5 seconds`",
                  "dans cette app, « Vérifier » arrête un test au bout de quelques secondes, avec le message « Ton code tourne trop longtemps »")
    t = t.replace("`./tester.sh` (le compilateur lancé sur la liste des fichiers)", "« Vérifier » (le compilateur lancé sur la liste des fichiers)")
    t = t.replace("VS Code affiche {PIEGE}", "le compilateur refuse (appuie sur « Essayer le piège » pour voir son message)")
    t = t.replace("{PIEGE}", "ce que montre le bouton « Essayer le piège »")
    t = re.sub(r"Les étapes sont dans `App\w+\.java`, chaque classe dans son fichier\.",
               "Chaque exercice a son onglet `App…java` (l'étape) et, souvent, l'onglet de la classe à compléter.", t)
    t = re.sub(r"Les deux étapes sont dans `AppRappels\.java`\.", "Chaque étape est une méthode de la classe `AppRappels`.", t)
    t = re.sub(r"et une étape dans `AppProgression\.java`\.", "et une étape dans la classe `AppProgression`.", t)
    t = re.sub(r"Lis le message de `\./tester\.sh Ex\d+`", "Lis le message affiché après « Vérifier »", t)
    t = t.replace("est celui de VS Code ; c'est aussi celui de `./tester.sh`.",
                  "est celui de VS Code ; dans cette app, javac écrit « constructor … cannot be applied to given types », expliqué en français sous le message.")
    t = t.replace("ECJ le signale, et", "VS Code le signale (javac, lui, ne dit rien), et")
    return t


def method_name(signature):
    m = re.search(r'(\w+)\s*\(', signature)
    return m.group(1)


def java_string(s):
    return '"' + s.replace('\\', '\\\\').replace('"', '\\"') + '"'


def parse_tests(tests_src, app):
    """Transforme le petit langage de tests en méthodes Java pour Verif."""
    tests, examples, montre, imports, helpers = [], [], [], [], []
    lines = tests_src.split('\n')
    i = 0
    while i < len(lines):
        line = lines[i]
        i += 1
        if not line.strip():
            continue
        if line.startswith('helper'):
            helpers.append(line.split()[1])
            continue
        if line.startswith('import '):
            imports.append(line.rstrip(';') + ';')
            continue
        if line.startswith('montre '):
            m_txt = line[len('montre '):].strip()
            m_txt = re.sub(r'^java src/\S+/(\w+)\.java\s+', r'main de \1 ', m_txt)
            montre.append(m_txt)
            continue
        mb = re.match(r'^"(.*)" \{\s*$', line)
        if mb:
            name = mb.group(1)
            body = []
            while i < len(lines) and lines[i] != '}':
                body.append(lines[i])
                i += 1
            i += 1  # '}'
            code = '\n'.join(body)
            tests.append({'nom': name, 'java': code})
            continue
        ml = re.match(r'^(ex )?"(.*?)" : (.*)$', line)
        if not ml:
            raise ValueError('ligne de test non comprise : ' + line)
        is_ex, name, rest = bool(ml.group(1)), ml.group(2), ml.group(3)
        rest_app = re.sub(r'(?<![\w.])(etape\d+)\(', r'app.\1(', rest)
        m_arr = re.match(r'^(.*) \[\]> (.*)$', rest_app)
        m_eq = re.match(r'^(.*) => (.*)$', rest_app)
        m_ap = re.match(r'^(.*) ~> (.*)$', rest_app)
        m_ex = re.match(r'^(.*) !> (\w+)(?: (".*"))?$', rest_app)
        if m_arr:
            expr, val = m_arr.group(1), m_arr.group(2)
            code = f'    assertArrayEquals({val}, {expr});'
            shown = (rest.split(' []> ')[0], re.sub(r'^new [\w.]+(\[\])+\s*', '', val))
        elif m_ex:
            expr, exc, msg = m_ex.group(1), m_ex.group(2), m_ex.group(3)
            code = f'    {exc} e = assertThrows({exc}.class, () -> {{ {expr}; }});'
            if msg:
                code += f'\n    assertEquals({msg}, e.getMessage(), "message de l\'exception");'
            shown = (rest.split(' !> ')[0], exc + (' ' + msg if msg else ''))
        elif m_ap:
            expr, val = m_ap.group(1), m_ap.group(2)
            code = f'    assertEquals({val}, {expr}, 1e-9);'
            shown = (rest.split(' ~> ')[0], val)
        elif m_eq:
            expr, val = m_eq.group(1), m_eq.group(2)
            code = f'    assertEquals({val}, {expr});'
            shown = (rest.split(' => ')[0], val)
        else:
            raise ValueError('ligne de test sans => ~> !> : ' + line)
        tests.append({'nom': name, 'java': code})
        if is_ex:
            examples.append({'nom': name, 'appel': shown[0], 'resultat': shown[1]})
    return tests, examples, montre, imports, helpers


def tests_class(app, tests, imports=(), helpers=()):
    tete = [f'package {PKG};', ''] if PKG else []
    parts = tete + ['import java.util.*;'] + sorted(set(imports)) + ['', 'public class Tests extends jm.Verif {']
    if 'source' in helpers:
        parts += [f'    /** Le code de la méthode, tel que tu l\'as écrit dans {app}.java (sans les commentaires). */',
                  f'    static String source(String methode) throws Exception {{ return extraire(fichier("{app}.java"), methode); }}', '']
    parts += ['    public static void main(String[] args) {', '        debut(args);']
    for t in tests:
        body = t['java']
        body = '\n'.join('        ' + l if l.strip() else '' for l in body.split('\n'))
        decl = f'            {app} app = new {app}();\n' if app else ''
        parts.append(f'        test({java_string(t["nom"])}, () -> {{\n{decl}{body}\n        }});')
    parts += ['        fin();', '    }', '}', '']
    return '\n'.join(parts)


def build():
    global PKG
    text = SRC.read_text(encoding='utf-8')
    if re.search(r'^package fr\.gouv\.finances\.enfip\.serie' + NUM + r'\.\w', text, re.M):   # des sous-packages : on garde les packages
        PKG = f'fr.gouv.finances.enfip.serie{NUM}'
    def sans_pkg(code):
        return code.strip('\n') + '\n' if PKG else strip_package(code)
    blocks = split_blocks(text)
    serie = {'items': [], 'paliers': []}
    palier = None
    # les imports d'une classe App… sont ceux de toutes ses étapes (comme dans le projet d'origine)
    imports_app = {}
    # les classes fournies (ou corrigées) d'un exercice, qu'un exercice suivant réutilise : nom complet -> fichier
    connues = {}
    for block in blocks:
        _, f0, s0 = parse_block(block)
        if f0.get('app'):
            imports_app.setdefault(f0['app'], set()).update(i.strip() for i in f0.get('imports', '').split(',') if i.strip())
        sources = [(k.split(' ', 1)[1], v) for k, v in s0.items() if k.startswith('fourni ')]
        if f0.get('fichier_classe') and s0.get('classe_solution'):
            sources.append((f0['fichier_classe'], s0['classe_solution']))
        for nom_f, code_f in sources:
            mp = re.search(r'^package ([\w.]+);', code_f, re.M)
            fq = (mp.group(1) + '.' if mp else '') + nom_f.split('/')[-1]
            connues.setdefault(fq, {'nom': nom_f + '.java', 'code': code_f.strip('\n') + '\n'})
    for block in blocks:
        header, fields, s = parse_block(block)
        if header.startswith('@@SERIE'):
            serie['titre'] = fields.get('theme')
            serie['memo'] = s.get('memo', '')
            serie['je_sais'] = s.get('je_sais', '')
            serie['notions_couvertes'] = s.get('notions_couvertes', '')
            serie['hors_cours'] = s.get('hors_cours', '')
            continue
        if header.startswith('@@PALIER'):
            m = re.match(r'@@PALIER (\d+) — (.*)$', header)
            palier = {'id': f'p{len(serie["paliers"]) + 1}', 'num': int(m.group(1)), 'titre': m.group(2).strip(),
                      'intro': adapt_text(s.get('intro', ''))}
            serie['paliers'].append(palier)
            continue
        if header.startswith('@@NOTION'):
            m = re.match(r'@@NOTION (\w+) · (.*)$', header)
            serie['items'].append({
                'kind': 'notion', 'id': 'notion-' + m.group(1), 'code_notion': m.group(1), 'titre': m.group(2).strip(),
                'palier': palier['id'], 'hors_cours': fields.get('horscours') == 'oui',
                'idee': adapt_text(s.get('idee', '')), 'syntaxe': s.get('syntaxe', ''), 'exemple': s.get('code', ''),
                'exemple_classe': fields.get('fichier'), 'retenir': adapt_text(s.get('retenir', '')),
                'piege': adapt_text(s.get('piege', '')), 'piege_code': s.get('piege_code', ''),
            })
            req = java_requis(s.get('code', '') + s.get('syntaxe', ''))
            if req:
                serie['items'][-1]['java_requis'], serie['items'][-1]['java_raison'] = req
                if '"""' in s.get('code', ''):   # la même chose sans bloc de texte, pour pouvoir l'exécuter ici
                    serie['items'][-1]['exemple_java11'] = sans_bloc_de_texte(s['code'])
            continue
        if not header.startswith('@@EX'):
            raise ValueError(header)
        m = re.match(r'@@EX (\d+) · P(\d+) · (.*)$', header)
        num, titre = int(m.group(1)), m.group(3).strip()
        ex = {'kind': 'exercice', 'id': f'ex{num:02d}', 'num': num, 'titre': titre, 'palier': palier['id'],
              'notions': fields.get('notions', ''), 'consigne': adapt_text(s.get('consigne', '')),
              'rappel': adapt_text(s.get('rappel', '')), 'indice': adapt_text(s.get('indice', '')),
              'decomposition': adapt_text(s.get('decomposition', '')), 'erreur': adapt_text(s.get('erreur', '')),
              'plus_loin': adapt_text(s.get('plus_loin', '')), 'exactitude': adapt_text(s.get('exactitude', ''))}
        if palier['titre'].startswith('Dépassement'):
            ex['hors_cours'] = True
        if s.get('squelette'):
            ex['a_corriger'] = True   # le code fourni est faux exprès : « Vérifier » le compile même s'il n'a pas changé
        if fields.get('type') == 'prediction':
            ex['type'] = 'prediction'
            ex['programme'] = s['programme'].strip('\n') + '\n'
            ex['programme_classe'] = fields['fichier']
            ex['solution_commentee'] = s.get('solution', '')
            serie['items'].append(ex)
            continue
        ex['type'] = 'code'
        app = fields['app']
        sig = fields['signature']
        mname = method_name(sig)
        vide = fields.get('etape_vide') == 'oui'
        avant = indent(s['avant']) if s.get('avant') else None
        apres = indent(s['apres']) if s.get('apres') else None
        propres = [i.strip() for i in fields.get('imports', '').split(',') if i.strip()]
        des_tests = [m for m in re.findall(r'^import ([\w.]+);?\s*$', s.get('tests', ''), re.M) if not m.startswith('java.')]
        imports = sorted({i for i in imports_app.get(fields.get('app'), ()) if i.startswith('java.')} | set(propres) | set(des_tests))
        marqueurs = '        // Votre code ici\n' + (indent(s['squelette']) if s.get('squelette') else '') + '\n        // Fin de votre code'
        files_sk, files_sol, files_err = [], [], []
        if vide:
            app_sk = app_source(app, sig, [avant, apres], imports)
            app_sol = app_sk
            app_err = app_sk
        else:
            app_sk = app_source(app, sig, [avant, marqueurs, apres], imports)
            sol = indent(s['solution'])
            app_sol = app_source(app, sig, [avant, '        // Votre code ici\n' + sol + '\n        // Fin de votre code', apres], imports)
            if s.get('erreur_code'):
                err = indent(s['erreur_code'])
                app_err = app_source(app, sig, [avant, '        // Votre code ici\n' + err + '\n        // Fin de votre code', apres], imports)
            else:
                app_err = app_sol
            if s.get('erreur_code2'):
                err2 = indent(s['erreur_code2'])
                app_err2 = app_source(app, sig, [avant, '        // Votre code ici\n' + err2 + '\n        // Fin de votre code', apres], imports)
                ex['variante_erreur2'] = [{'nom': app + '.java', 'code': app_err2}]
        classe = fields.get('fichier_classe')
        fournis = [(k.split(' ', 1)[1], v) for k, v in s.items() if k.startswith('fourni ')]
        if classe:
            c_sk = sans_pkg(s['classe_squelette'])
            c_sol = sans_pkg(s['classe_solution'])
            c_err = sans_pkg(s['erreur_classe']) if s.get('erreur_classe') else c_sol
            files_sk.append({'nom': classe + '.java', 'code': c_sk, 'modifiable': True})
            files_sol.append({'nom': classe + '.java', 'code': c_sol})
            files_err.append({'nom': classe + '.java', 'code': c_err})
        # une classe d'un exercice précédent que celui-ci utilise : ajoutée en lecture seule
        deja = {f['nom'] for f in files_sk} | {nom_f + '.java' for nom_f, _ in fournis} | ({classe + '.java'} if classe else set())
        for fq in imports:
            c = connues.get(fq)
            if c and c['nom'] not in deja and PKG:
                fournis.append((c['nom'][:-5], c['code']))
                deja.add(c['nom'])
        files_sk.append({'nom': app + '.java', 'code': app_sk, 'modifiable': not vide})
        files_sol.append({'nom': app + '.java', 'code': app_sol})
        files_err.append({'nom': app + '.java', 'code': app_err})
        for nom_f, code_f in fournis:
            for lst in (files_sk, files_sol, files_err):
                lst.append({'nom': nom_f + '.java', 'code': sans_pkg(code_f), 'modifiable': False})
        req = java_requis(s.get('solution', '') + s.get('classe_solution', ''))
        if req:
            ex['java_requis'], ex['java_raison'] = req   # l'app fait tourner Java 11
        tests, examples, montre, timports, helpers = parse_tests(s['tests'], app)
        if 'variante_erreur2' in ex:
            ex['variante_erreur2'] = [f for f in files_sol if f['nom'] != app + '.java'] + ex['variante_erreur2']
        ex.update({'app': app, 'methode': mname, 'signature': sig, 'etape_vide': vide, 'fichiers': files_sk,
                   'solution': files_sol, 'variante_erreur': files_err,
                   'tests_java': tests_class(app, tests, timports + [f'import {i};' for i in imports], helpers), 'tests_noms': [t['nom'] for t in tests],
                   'exemples': examples, 'montre': montre})
        serie['items'].append(ex)
    plus_path = ROOT / 'tools' / 'notions-plus.json'
    if plus_path.exists() and NUM == '4':   # les compléments écrits pour la série 4
        plus = json.loads(plus_path.read_text(encoding='utf-8'))
        for it in serie['items']:
            if it['kind'] != 'notion':
                continue
            c = it['code_notion']
            it['en_bref'] = plus['en_bref'].get(c, '')
            it['exemples_plus'] = plus['exemples_plus'].get(c, [])
            it['complement'] = plus['complement'].get(c, '')
    OUT.parent.mkdir(exist_ok=True)
    OUT.write_text(json.dumps(serie, ensure_ascii=False, indent=1), encoding='utf-8')
    n_ex = sum(1 for i in serie['items'] if i['kind'] == 'exercice')
    n_no = sum(1 for i in serie['items'] if i['kind'] == 'notion')
    print(f'{n_ex} exercices, {n_no} notions, {len(serie["paliers"])} paliers -> {OUT}')


if __name__ == '__main__':
    build()
