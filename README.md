# Java mobile — les séries 1 à 6 et le projet « Le cinéma »

Une app web pour s'entraîner à Java **sur téléphone** : on écrit du vrai code, il est **compilé par javac** et **testé** directement dans le navigateur (Java 11, comme le cours ENFiP Java SE 11). Rien n'est envoyé sur un serveur.

**Ouvrir l'app : https://maximejb.github.io/java-mobile/**

## Ce qu'il y a dedans
- **Un menu des cours** (en haut : « Java · Série 4 ▾ », ou « Changer de cours » en haut de la liste). Chaque cours garde son code et sa progression.
  - Série 1 · Types et opérateurs — Série 2 · Les structures de contrôle — Série 3 · La classe String — Série 4 · La classe en Java — Série 5 · Les packages et les classes enveloppantes — Série 6 · Les collections et l'architecture en couches : 40 exercices et 10 à 14 notions chacune, dans l'ordre des paliers.
  - **Le cinéma** : un projet guidé en 23 étapes (forme du TP-List puis du TP04). Les fichiers sont communs à toutes les étapes ; chaque étape a ses tests JUnit 5, un bouton « Lancer App », une aide (indice → lignes à trous → corrigé, qu'on peut écrire dans le projet d'un appui).
- Pour chaque exercice : la consigne, les fichiers (classe à compléter, étape `App…`, classes fournies en lecture seule, packages compris), un bouton **Vérifier** qui compile et lance les tests, et une **aide graduée** (indice → décomposition → erreur fréquente → solution).
- Les erreurs de compilation sont expliquées **en français**, avec la ligne marquée dans l'éditeur.
- **Code libre** : écrire et exécuter n'importe quel programme, en un ou plusieurs fichiers (onglets), avec une zone « Entrée » pour `Scanner`.
- Barre de symboles au-dessus du clavier, indentation automatique, sauvegarde automatique du code et de la progression.
- Chargement de Java visible : barre de progression et pourcentage en haut ; si rien ne bouge pendant 30 s, l'app le signale et propose « Relancer Java ».

### Limite connue
Java 11 ne connaît ni le switch à flèches (Java 14) ni les blocs de texte `"""` (Java 15). Les 4 exercices et les 2 notions qui s'en servent (série 2 : ex 32 à 34 et notion H2 ; série 3 : ex 3 et notion N1) le disent en haut de page ; ils ne comptent pas dans la progression. La notion N1 de la série 3 a aussi une version Java 11 de son exemple, exécutable.

## Comment ça marche
- [CheerpJ](https://cheerpj.com) fait tourner une JVM Java 11 en WebAssembly dans le navigateur ; on utilise le `javac` qu'elle contient. CheerpJ est gratuit pour un usage personnel.
- `java/` (package `jm`) : `Verif` (les assertions de JUnit 5, messages en français), `_G` (garde-fou : chaque condition de boucle devient `jm._G.c() && (condition)`, pour arrêter une boucle infinie au bout de quelques secondes), `Lanceur` (Code libre), `Javac` (range les fichiers dans de vrais dossiers quand deux packages ont une classe du même nom), `JUnit` (lance des classes de test JUnit 5 : `@Test`, `@Order`, `@DisplayName`).
- `java/junit/` : les annotations et `Assertions` de JUnit 5 dont ont besoin les tests du cinéma (`Assertions` réutilise `Verif`).
- Stockage : la série 4 garde ses clés d'origine (`jm1:code:ex05`, `jm1:etat`…) ; les autres cours ont un préfixe (`jm1:s5/…`, `jm1:cinema/…`). Liens : `#ex05` (série 4), `#s5:ex05`, `#cinema:e07`, `#cours` (le menu).
- `js/ressources-java11.json` : la liste des morceaux de la JVM dont l'app a besoin (obtenue avec `cjGetRuntimeResources()`), téléchargés d'un coup au démarrage (`preloadResources`).

## Pour les développeurs
```bash
python3 tools/build_serie.py 5       # régénère data/serie5.json depuis tools/serie5-source.txt (N = 1 à 6)
python3 tools/verifier_local.py 5    # vérifie la série avec le JDK local (javac --release 11) et remplit {MSG}
python3 tools/build_cinema.py        # régénère data/cinema.json depuis tools/cinema/
python3 tools/verifier_cinema.py     # vérifie les 23 étapes du cinéma
python3 tools/test_navigateur.py https://maximejb.github.io/java-mobile/ --complet --cours serie5   # dans le navigateur
python3 tools/test_navigateur.py https://maximejb.github.io/java-mobile/ --seulement-cours          # menu et projet
```
`verifier_local.py` a besoin de `node` (il applique le garde-fou de `js/java.js` via `tools/instrumenter.js`).

Le site est publié par GitHub Pages depuis la branche `gh-pages` : pousser `main` puis `git push origin main:gh-pages`.

Le contrôle qualité est dans [`docs/CONTROLE-QUALITE.md`](docs/CONTROLE-QUALITE.md), l'audit dans [`docs/AUDIT.md`](docs/AUDIT.md).
