"""Convertit le projet « Le cinéma » (23 étapes, tests JUnit 5) en data/cinema.json pour l'app.

Usage : python3 tools/build_cinema.py   (depuis la racine du dépôt)
Les fichiers du projet viennent de tools/cinema/ (projet.py, tests.py, readme.py, Outils.java).
"""
import json
import re
import sys
import textwrap
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ICI = ROOT / 'tools' / 'cinema'
sys.path.insert(0, str(ICI))
import projet  # noqa: E402
import readme  # noqa: E402
import tests  # noqa: E402

OUT = ROOT / 'data' / 'cinema.json'
PKG = 'fr.gouv.finances.enfip.cinema'


def court(chemin):
    return chemin.replace(projet.BASE, '')


def sans_texte(source):
    source = re.sub(r"/\*.*?\*/", " ", source, flags=re.S)
    source = re.sub(r"//[^\n]*", " ", source)
    return re.sub(r'"(\\.|[^"\\])*"', '""', source)


def nettoyer_imports(source):
    """Retire les import inutilisés (même règle que le projet d'origine)."""
    lignes = source.split("\n")
    corps = sans_texte("\n".join(l for l in lignes if not l.startswith("import ")))
    garde = []
    for l in lignes:
        m = re.match(r"import (static )?([\w.]+)\.(\w+|\*);", l)
        if not m:
            garde.append(l)
            continue
        nom = m.group(3)
        if nom == "*":
            if m.group(2).endswith("Assertions") and not re.search(r"\b(assert\w*|fail)\s*\(", corps):
                continue
            if m.group(2).endswith("Outils"):
                utiles = ["attribut", "valeur", "appeler", "lignesApp", "appAffiche", "capturer", "lignes"]
                if not any(re.search(r"\b" + u + r"\s*\(", corps) for u in utiles):
                    continue
            garde.append(l)
            continue
        if re.search(r"\b" + nom + r"\b", corps):
            garde.append(l)
    return re.sub(r"\n{3,}", "\n\n", "\n".join(garde))


def adapter(t):
    """Adapte les phrases écrites pour VS Code à l'app."""
    if not t:
        return t
    t = re.sub(r"Lance `App` : clique sur \*\*Run\*\* juste au-dessus de `public static void main`\.",
               "Appuie sur « Lancer App » (sous l'éditeur).", t)
    t = re.sub(r"Lance `App` \(\*\*Run\*\*[^)]*\)", "Appuie sur « Lancer App »", t)
    t = t.replace("clique sur **Run**", "appuie sur « Lancer App »")
    t = t.replace("Lance `App`", "Appuie sur « Lancer App »")
    t = t.replace("(sélectionne-les, puis `Ctrl+:` sur un clavier français, ou `Ctrl+/`)",
                  "(sélectionne-les, puis appuie sur la touche `//` de la barre de symboles ; ou efface les `//` au début de chaque ligne)")
    t = t.replace(" Garde-le ouvert à côté (clic droit sur l'onglet, *Fractionner à droite*).",
                  " Chaque étape te montre sa méthode jumelle, sous « Modèle ».")
    return sans_doc(t)


def sans_doc(t):
    """« Doc : section 6 (« a un » = un attribut). » : la doc du TP n'est pas dans l'app ; on garde l'explication."""
    def r(m):
        x = (m.group(1) or '').strip()
        if not x or re.match(r'(pourquoi|comment)\b', x):
            return ''
        return ' ' + (x[0].upper() + x[1:] if x[0].isalpha() else x) + '.'
    t = re.sub(r'\s*Doc : sections? [\d ,et]+(?:, exemple \d+)?(?: \(((?:[^()]|\([^()]*\))*)\))?\.', r, t)
    return t.strip()


def sans_duree(t):
    return re.sub(r'\s*Environ \d+ minutes\.', '', t).strip()


CODE_CINE = {
    '(voir le README)': "(voir la consigne de l'étape 23)",
}


def code_app(code):
    for a, b in CODE_CINE.items():
        code = code.replace(a, b)
    return code


def membres(code):
    """Les membres d'une classe (attributs, constructeur, méthodes) avec leur commentaire : nom -> texte."""
    lignes = code.split('\n')
    res, i = {}, 0
    while i < len(lignes):
        l = lignes[i]
        m = re.match(r'^    (?:public|private|protected)[^=;(]*?\b(\w+)\s*(\(|;|=)', l)
        if not m:
            i += 1
            continue
        debut = i
        while debut > 0 and re.match(r'^    (//|@)', lignes[debut - 1]):
            debut -= 1
        if m.group(2) == '(':
            prof, j = 0, i
            while True:
                prof += lignes[j].count('{') - lignes[j].count('}')
                if prof == 0 and '}' in lignes[j]:
                    break
                j += 1
        else:
            j = i
        res[m.group(1)] = textwrap.dedent('\n'.join(lignes[debut:j + 1]))
        i = j + 1
    return res


def code_du_modele(modele, modele_src):
    """Le code des méthodes de ListeDAttente citées dans « Modèle », pour l'afficher dans l'étape."""
    if 'ListeDAttente' not in modele and not re.search(r'^`\w+`', modele):
        return ''
    ms = membres(modele_src)
    noms = [n.rstrip('()') for n in re.findall(r'`([\w]+(?:\(\))?)`', modele)]
    if 'constructeur' in modele:
        noms.append('ListeDAttente')
    garde = [ms[n] for n in dict.fromkeys(noms) if n in ms]
    return '\n\n'.join(garde)


def tableaux_en_listes(t):
    """Les tableaux markdown deviennent des listes « a → b » (plus lisibles sur un téléphone)."""
    out = []
    for l in t.split('\n'):
        m = re.match(r'^\|(.*)\|\s*$', l)
        if not m:
            out.append(l)
            continue
        cellules = [c.strip() for c in m.group(1).split('|')]
        if all(re.fullmatch(r'-+', c) for c in cellules):
            continue
        out.append('- ' + ' → '.join(cellules))
    texte = '\n'.join(out)
    # la ligne d'en-tête du tableau devient un titre de liste
    texte = re.sub(r'^- (TP-List → Cinéma|Cinéma → TP04 \(MIAM\))$', r'**\1 :**', texte, flags=re.M)
    return texte.replace('---\n', '').strip()


def noms_des_tests(code):
    """Les @DisplayName des méthodes @Test, dans l'ordre de @Order."""
    tests_ = []
    for m in re.finditer(r'@Test\s*\n\s*@Order\((\d+)\)\s*\n\s*@DisplayName\("((?:[^"\\]|\\.)*)"\)', code):
        tests_.append((int(m.group(1)), m.group(2).replace('\\"', '"')))
    return [n for _, n in sorted(tests_)]


def lanceur(n):
    return (f'package {PKG};\n\n'
            f'/** Lance les tests de l\'étape {n}. */\n'
            f'public class Tests {{\n'
            f'    public static void main(String[] args) {{\n'
            f'        jm.JUnit.lancer(args, Etape{n:02d}Test.class);\n'
            f'    }}\n'
            f'}}\n')


def build():
    depart = {k: code_app(v) for k, v in projet.etat(0).items()}
    fin = {k: code_app(v) for k, v in projet.etat(projet.DERNIERE).items()}
    ordre = ['App.java', 'metier/Film.java', 'service/ListeDAttente.java', 'service/Programme.java',
             'metier/Seance.java', 'metier/Cinema.java', 'service/Caissier.java']
    chemins = sorted(depart, key=lambda c: ordre.index(court(c)) if court(c) in ordre else 99)
    modeles = {'service/ListeDAttente.java'}
    fichiers = [{'nom': court(c), 'code': depart[c], 'modifiable': court(c) not in modeles} for c in chemins]
    solution = [{'nom': court(c), 'code': fin[c]} for c in chemins]
    outils = (ICI / 'Outils.java').read_text(encoding='utf-8')
    tests_java = {nom: nettoyer_imports(code) for nom, code in tests.fichiers().items()}

    cours = {
        'id': 'cinema', 'type': 'projet', 'titre': 'Le cinéma', 'package': PKG,
        'intro': ("Un seul projet qui grandit en 23 petites étapes : les étapes 1 à 14 ont "
                  "la forme du TP-List, les étapes 15 à 23 celle du TP04.\n\n"
                  "- **Tout existe déjà** : les fichiers, les classes, et toutes les méthodes avec leur première ligne.\n"
                  "- **Tout compile dès le départ** : « Lancer App » marche à chaque étape.\n"
                  "- **L'endroit où écrire est marqué** par un commentaire `// TODO étape N`.\n"
                  "- **Chaque étape a un modèle déjà écrit** dans le projet, de la même forme.\n"
                  "- Les syntaxes nouvelles arrivent d'abord **en lignes à trous** (`____`), dans l'Aide.\n\n"
                  "Les fichiers sont partagés par toutes les étapes : ce que tu écris à l'étape 3 est encore là à "
                  "l'étape 4. Ne modifie pas `service/ListeDAttente.java` : c'est le modèle (il est en lecture seule)."),
        'fichiers': fichiers,
        'solution_finale': solution,
        'caches': [{'nom': 'outils/Outils.java', 'code': outils}],
        'parties': [], 'items': [],
    }
    partie = None
    for e in readme.ETAPES:
        if e[0] == 'TP_LIST':
            cours['parties'][-1]['apres'] = tableaux_en_listes(readme.TP_LIST)
            continue
        if e[0] == 'TP04':
            cours['parties'][-1]['apres'] = tableaux_en_listes(readme.TP04)
            continue
        if isinstance(e[0], str):
            partie = {'id': f'p{len(cours["parties"]) + 1}', 'num': len(cours['parties']) + 1,
                      'titre': e[0].split('·', 1)[-1].strip(), 'titre_complet': e[0], 'intro': sans_duree(adapter(e[1]))}
            cours['parties'].append(partie)
            continue
        n, titre, minutes, modele, sujet, clair, indice, aide = e[:8]
        apres = e[8] if len(e) > 8 else None
        morceaux = [(c, code_app(a), code_app(b)) for c, a, b in projet.morceaux_de(n)]
        touches = []
        for chemin, _, _ in morceaux:
            if court(chemin) not in touches:
                touches.append(court(chemin))
        test_code = tests_java[f'Etape{n:02d}Test.java']
        cours['items'].append({
            'kind': 'etape', 'id': f'e{n:02d}', 'num': n, 'titre': titre, 'minutes': minutes, 'palier': partie['id'],
            'ou': adapter(readme.ou(n)), 'modele': adapter(modele),
            'modele_code': code_du_modele(modele, depart[projet.S + 'ListeDAttente.java']), 'sujet': sujet, 'clair': adapter(clair),
            'indice': adapter(indice), 'aide': aide, 'pour_verifier': adapter(apres) if apres else '',
            'fichiers_etape': touches,
            'morceaux': [{'nom': court(c), 'avant': a, 'apres': b} for c, a, b in morceaux],
            'corrige': [{'nom': court(c), 'code': textwrap.dedent(b).strip('\n')} for c, _, b in morceaux],
            'tests_java': lanceur(n),
            'tests_fichiers': [{'nom': f'Etape{n:02d}Test.java', 'code': test_code}],
            'tests_noms': noms_des_tests(test_code),
        })
    OUT.write_text(json.dumps(cours, ensure_ascii=False, indent=1), encoding='utf-8')
    print(f'{len(cours["items"])} étapes, {len(cours["parties"])} parties -> {OUT}')


if __name__ == '__main__':
    build()
