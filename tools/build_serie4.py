"""Convertit la source de la Série 4 (format @@EX / @@NOTION) en data/serie4.json pour l'app.

Usage : python3 tools/build_serie4.py  (depuis la racine du dépôt)
"""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / 'tools' / 'serie4-source.txt'
OUT = ROOT / 'data' / 'serie4.json'


def split_blocks(text):
    return [b for b in re.split(r'\n(?=@@)', text) if b.strip()]


def parse_block(block):
    lines = block.split('\n')
    header = lines[0]
    fields, sections, order = {}, {}, []
    cur = None
    for line in lines[1:]:
        m = re.match(r'^>>(\w+)\s*$', line)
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


def app_source(app, signature, body_parts):
    body = '\n'.join(p for p in body_parts if p is not None)
    return f'public class {app} {{\n\n    {signature} {{\n{body}\n    }}\n}}\n'


def adapt_text(t):
    """Adapte les consignes écrites pour VS Code et le terminal à l'app."""
    if not t:
        return t
    t = re.sub(r" Puis lance-le avec `java [^`]+` et compare\.",
               " Puis appuie sur « Vérifier » : l'app lance le programme et compare ligne par ligne.", t)
    t = re.sub(r"\n- Tu peux aussi lancer ton programme seul[^\n]*", "\n- Tu peux aussi copier ta classe dans « Code libre » et l'exécuter seule.", t)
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
    tests, examples, montre, imports = [], [], [], []
    lines = tests_src.split('\n')
    i = 0
    while i < len(lines):
        line = lines[i]
        i += 1
        if not line.strip() or line.startswith('helper'):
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
        m_eq = re.match(r'^(.*) => (.*)$', rest_app)
        m_ap = re.match(r'^(.*) ~> (.*)$', rest_app)
        m_ex = re.match(r'^(.*) !> (\w+)(?: (".*"))?$', rest_app)
        if m_ex:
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
    return tests, examples, montre, imports


def tests_class(app, tests, imports=()):
    parts = ['import java.util.*;'] + sorted(set(imports)) + ['', 'public class Tests extends Verif {', '    public static void main(String[] args) {', '        debut(args);']
    for t in tests:
        body = t['java']
        body = '\n'.join('        ' + l if l.strip() else '' for l in body.split('\n'))
        decl = f'            {app} app = new {app}();\n' if app else ''
        parts.append(f'        test({java_string(t["nom"])}, () -> {{\n{decl}{body}\n        }});')
    parts += ['        fin();', '    }', '}', '']
    return '\n'.join(parts)


def build():
    text = SRC.read_text(encoding='utf-8')
    blocks = split_blocks(text)
    serie = {'items': [], 'paliers': []}
    palier = None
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
            continue
        if not header.startswith('@@EX'):
            raise ValueError(header)
        m = re.match(r'@@EX (\d+) · P(\d+) · (.*)$', header)
        num, titre = int(m.group(1)), m.group(3).strip()
        ex = {'kind': 'exercice', 'id': f'ex{num:02d}', 'num': num, 'titre': titre, 'palier': palier['id'],
              'notions': fields.get('notions', ''), 'consigne': adapt_text(s.get('consigne', '')),
              'rappel': adapt_text(s.get('rappel', '')), 'indice': adapt_text(s.get('indice', '')),
              'decomposition': adapt_text(s.get('decomposition', '')), 'erreur': adapt_text(s.get('erreur', '')),
              'plus_loin': s.get('plus_loin', ''), 'exactitude': s.get('exactitude', '')}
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
        marqueurs = '        // Votre code ici\n\n        // Fin de votre code'
        files_sk, files_sol, files_err = [], [], []
        if vide:
            app_sk = app_source(app, sig, [avant, apres])
            app_sol = app_sk
            app_err = app_sk
        else:
            app_sk = app_source(app, sig, [avant, marqueurs, apres])
            sol = indent(s['solution'])
            app_sol = app_source(app, sig, [avant, '        // Votre code ici\n' + sol + '\n        // Fin de votre code', apres])
            if s.get('erreur_code'):
                err = indent(s['erreur_code'])
                app_err = app_source(app, sig, [avant, '        // Votre code ici\n' + err + '\n        // Fin de votre code', apres])
            else:
                app_err = app_sol
        classe = fields.get('fichier_classe')
        if classe:
            c_sk = strip_package(s['classe_squelette'])
            c_sol = strip_package(s['classe_solution'])
            c_err = strip_package(s['erreur_classe']) if s.get('erreur_classe') else c_sol
            files_sk.append({'nom': classe + '.java', 'code': c_sk, 'modifiable': True})
            files_sol.append({'nom': classe + '.java', 'code': c_sol})
            files_err.append({'nom': classe + '.java', 'code': c_err})
        files_sk.append({'nom': app + '.java', 'code': app_sk, 'modifiable': not vide})
        files_sol.append({'nom': app + '.java', 'code': app_sol})
        files_err.append({'nom': app + '.java', 'code': app_err})
        tests, examples, montre, imports = parse_tests(s['tests'], app)
        ex.update({'app': app, 'methode': mname, 'signature': sig, 'etape_vide': vide, 'fichiers': files_sk,
                   'solution': files_sol, 'variante_erreur': files_err,
                   'tests_java': tests_class(app, tests, imports), 'tests_noms': [t['nom'] for t in tests],
                   'exemples': examples, 'montre': montre})
        serie['items'].append(ex)
    plus_path = ROOT / 'tools' / 'notions-plus.json'
    if plus_path.exists():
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
