# Java mobile — Série 4 (les classes)

Une app web pour s'entraîner à Java **sur téléphone** : on écrit du vrai code, il est **compilé par javac** et **testé** directement dans le navigateur (Java 11, comme le cours ENFiP Java SE 11). Rien n'est envoyé sur un serveur.

**Ouvrir l'app : https://maximejb.github.io/java-mobile/**

## Ce qu'il y a dedans
- Les **40 exercices** et les **13 notions** de la Série 4 (la classe en Java), dans l'ordre des paliers. Chaque notion a un « En bref », 3 à 5 exemples exécutables (dont des exemples en deux fichiers, comme en TP) et son piège.
- Pour chaque exercice : la consigne, le fichier à compléter (et l'étape `App…` qui l'utilise), un bouton **Vérifier** qui compile et lance les tests, et une **aide graduée** (indice → décomposition → erreur fréquente → solution).
- Les erreurs de compilation sont expliquées **en français**, avec la ligne marquée dans l'éditeur.
- **Code libre** : écrire et exécuter n'importe quel programme, en un ou plusieurs fichiers (onglets), avec une zone « Entrée » pour `Scanner`.
- Barre de symboles au-dessus du clavier, indentation automatique, sauvegarde automatique du code et de la progression.
- Chargement de Java visible : barre de progression et pourcentage en haut ; si rien ne bouge pendant 30 s, l'app le signale et propose « Relancer Java ».

## Comment ça marche
- [CheerpJ](https://cheerpj.com) fait tourner une JVM Java 11 en WebAssembly dans le navigateur ; on utilise le `javac` qu'elle contient. CheerpJ est gratuit pour un usage personnel.
- `java/Verif.java` : un petit moteur de tests (les mêmes assertions que JUnit 5, messages en français).
- `java/_G.java` : un garde-fou ; l'app transforme chaque condition de boucle en `_G.c() && (condition)` pour arrêter une boucle infinie au bout de quelques secondes, et coupe une sortie sans fin.
- `tools/notions-plus.json` : les « En bref » et les exemples ajoutés aux notions.
- `js/ressources-java11.json` : la liste des morceaux de la JVM dont l'app a besoin (obtenue avec `cjGetRuntimeResources()`). Ils sont téléchargés d'un coup au démarrage (`preloadResources`), ce qui donne un vrai pourcentage et moins d'allers-retours réseau.
- `data/serie4.json` est généré depuis `tools/serie4-source.txt` (la source de la série).

## Pour les développeurs
```bash
python3 tools/build_serie4.py        # régénère data/serie4.json
python3 tools/verifier_local.py      # vérifie les 40 exercices avec le JDK local (javac --release 11)
python3 tools/test_navigateur.py https://maximejb.github.io/java-mobile/ --complet   # test de bout en bout (Playwright)
```
Le site est publié par GitHub Pages depuis la branche `gh-pages` : pousser `main` puis `git push origin main:gh-pages`.

Le contrôle qualité est dans [`docs/CONTROLE-QUALITE.md`](docs/CONTROLE-QUALITE.md), l'audit dans [`docs/AUDIT.md`](docs/AUDIT.md).
