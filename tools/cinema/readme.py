"""Le README du projet « Le cinéma »."""
import os
import textwrap

import projet

# (n, titre, minutes, modèle, sujet style TP, en clair, indice, aide (code à trous), après (facultatif))
ETAPES = [
    ("Partie 1 · Le film", "Une seule classe, `metier/Film.java`, puis `App.java`. Environ 17 minutes."),

    (1, "Les attributs duree et genre", 3,
     "la ligne `private String titre;`, juste au-dessus du TODO.",
     "Un `Film` a un titre (`titre`), une durée en minutes (`duree`) et un genre (`genre`).",
     "« Un film **a** un titre » veut dire : un attribut. Le titre est déjà déclaré. Écris deux lignes de la même "
     "forme : `duree` est un nombre entier (`int`), `genre` est un texte (`String`).",
     "Une ligne = `private` + le type + le nom + `;`. Doc : section 6 (« a un » = un attribut).",
     "private ____ duree;\nprivate ____ genre;"),

    (2, "Le constructeur", 3,
     "la ligne `this.titre = titre;`, juste au-dessus du TODO.",
     "Pour créer un film, on utilise un constructeur qui reçoit le titre, la durée et le genre.",
     "Le constructeur existe déjà et reçoit déjà les trois valeurs entre ses parenthèses, mais il ne range que le "
     "titre. Range aussi la durée et le genre : deux lignes de la même forme.",
     "À gauche du `=`, `this.duree` : l'attribut de l'objet. À droite, `duree` : la valeur reçue entre les "
     "parenthèses. Doc : section 3, exemple 2.",
     "this.____ = ____;\nthis.____ = ____;"),

    (3, "Les getters", 3,
     "la méthode `getTitre()`, juste au-dessus.",
     "On doit pouvoir obtenir la durée et le genre d'un film.",
     "« Obtenir » veut dire : un getter. Les méthodes `getDuree()` et `getGenre()` sont déjà écrites, mais elles "
     "renvoient une fausse valeur (`0` et `null`) pour que tout compile. Remplace chaque fausse valeur par le bon "
     "attribut.",
     "`getTitre()` fait `return titre;`. Doc : section 8.",
     "return ____;"),

    (4, "toString", 5,
     "la première ligne du `toString` de `service/ListeDAttente.java` : du texte entre guillemets, une valeur, "
     "du texte, collés avec `+`.",
     "Un film dispose d'une méthode `toString` qui retourne une String contenant ses informations : "
     "`Le Roi lion - 88 min - animation`",
     "`toString` est déjà là et renvoie seulement le titre. Fais-lui renvoyer le titre, la durée et le genre, "
     "séparés par ` - ` et ` min - `. Une seule ligne à changer.",
     "Le texte fixe va entre guillemets, les attributs sans guillemets, et `+` colle les morceaux. Attention aux "
     "espaces autour des tirets. Doc : section 2 (renvoyer, ce n'est pas afficher).",
     "return titre + \"____\" + duree + \"____\" + genre;"),

    (5, "Le troisième film dans App", 3,
     "les lignes `Film roiLion = new Film(...);` et `System.out.println(roiLion);`, juste au-dessus de chaque TODO.",
     "Dans `App`, créez le film « Le Voyage de Chihiro » (125 minutes, animation), puis affichez-le.",
     "Deux lignes à écrire, chacune copiée sur celle du dessus : une qui crée l'objet `chihiro`, une qui l'affiche. "
     "`println` appelle tout seul le `toString` de l'étape 4.",
     "`Film chihiro = new Film(...);` : le type, le nom de la variable, `new`, puis les trois valeurs dans l'ordre "
     "du constructeur. Doc : sections 2 et 5.",
     "Film ____ = new Film(\"____\", ____, \"____\");\nSystem.out.println(____);",
     "Lance `App` : clique sur **Run** juste au-dessus de `public static void main`. Les trois premières lignes "
     "affichées sont tes trois films."),

    ("Partie 2 · Le programme", "Une classe, `service/Programme.java`, qui range des films dans une liste. "
     "Son **modèle** est `service/ListeDAttente.java`, déjà écrit : il range des prénoms, et chacune de ses "
     "méthodes a une jumelle dans `Programme`. Garde-le ouvert à côté (clic droit sur l'onglet, "
     "*Fractionner à droite*). Environ 45 minutes."),

    (6, "La liste de films", 4,
     "dans `ListeDAttente.java`, l'attribut `prenoms` et la ligne du constructeur.",
     "Le programme est composé d'une liste de films (`films`).",
     "« Est composé d'une liste » veut dire : un attribut de type liste, créé vide dans le constructeur. Deux "
     "lignes : la déclaration en haut, la création dans le constructeur. Les `import` de `List` et `ArrayList` sont "
     "déjà là.",
     "Copie les deux lignes du modèle en remplaçant `String` par `Film` et `prenoms` par `films`. Doc : section 10.",
     "private List<____> films;\n\nfilms = new ____<>();"),

    (7, "Ajouter et compter", 3,
     "`ajouterPrenom` et `nombreDePrenoms`.",
     "On peut ajouter un film au programme, et obtenir le nombre de films.",
     "Les méthodes `ajouterFilm` et `nombreDeFilms` sont déjà là. Une ligne dans chacune.",
     "`add` range un élément dans la liste, `size()` compte les éléments.",
     "films.____(film);\n\nreturn films.____();"),

    (8, "Ce film-là est-il au programme ?", 2,
     "`contientPrenom`.",
     "On peut savoir si un film est au programme.",
     "`contientFilm` reçoit un objet `Film` et répond `true` ou `false`. Une ligne.",
     "`contains` répond à la question « cet objet-là est-il dans la liste ? ».",
     "return films.____(film);"),

    (9, "Chercher un film par son titre", 6,
     "`contientPrenomCommencantPar`.",
     "On peut savoir si un film portant un titre donné est au programme.",
     "Cette fois on reçoit un **titre** (un texte), pas un objet `Film` : `contains` ne suffit plus. Il faut regarder "
     "les films un par un et comparer leur titre. Les lignes sont déjà écrites, en commentaire : **décommente-les** "
     "(sélectionne-les, puis `Ctrl+:` sur un clavier français, ou `Ctrl+/`), puis remplace les deux `____`. Laisse "
     "`return false;` en dessous de la boucle : on ne peut dire « non » qu'après avoir tout regardé.",
     "Premier trou : la liste qu'on parcourt. Deuxième trou : « le titre de ce film est égal au titre reçu ». Deux "
     "textes se comparent avec `equals`, jamais avec `==`. Doc : section 11.",
     "for (Film film : films) {\n    if (film.____().equals(____)) {\n        return true;\n    }\n}\nreturn false;"),

    (10, "Retirer un film par son titre", 6,
     "`retirerPrenomCommencantPar`.",
     "On peut retirer un film du programme à partir de son titre (attention, on ne retire qu'un film à la fois). "
     "La méthode retourne le film retiré, ou `null` si aucun film ne porte ce titre.",
     "La même recherche qu'à l'étape 9, mais avec un numéro de case `i`, parce que `remove(i)` a besoin du "
     "numéro. Et dès qu'on a retiré un film, on s'arrête (`return`) : c'est ce qui garantit qu'on n'en retire qu'un. "
     "Décommente, puis remplace les trois `____`.",
     "Trou 1 : combien de films ? Trou 2 : le titre du film de la case `i` est égal à `titre`. Trou 3 : retire la "
     "case `i` ; `remove(i)` renvoie le film qu'elle contenait. Doc : section 10.",
     "for (int i = 0; i < films.____(); i++) {\n    if (films.get(i).____().equals(titre)) {\n"
     "        return films.____(i);\n    }\n}\nreturn null;"),

    (11, "Les films d'un genre", 6,
     "`prenomsCommencantPar`.",
     "On peut obtenir la collection des films du programme qui correspondent à un genre donné.",
     "On fabrique une **nouvelle** liste, `resultat`, et on y range les films du bon genre. Le programme lui-même "
     "ne change pas. Décommente les 7 lignes, remplace les deux `____`, puis supprime le `return new ArrayList<>();` "
     "du bas : Java refuse une ligne placée après un `return` (« Unreachable code »).",
     "Trou 1 : le genre de ce film est égal à `genre`. Trou 2 : ajoute `film` dans `resultat`.",
     "List<Film> resultat = new ArrayList<>();\nfor (Film film : films) {\n    if (film.____().equals(genre)) {\n"
     "        resultat.____(film);\n    }\n}\nreturn resultat;"),

    (12, "La durée totale", 7,
     "`nombreTotalDeLettres`.",
     "On peut obtenir la durée totale du programme, en minutes.",
     "Additionner : un `total` qui part de 0 et grossit à chaque film. La première et la dernière ligne sont "
     "données en commentaire : décommente-les, supprime le `return 0;`, et écris **toi-même** la boucle entre les "
     "deux. C'est la première fois que tu l'écris sans trous, mais tu l'as déjà vue aux étapes 9 et 11.",
     "La boucle de l'étape 9 : `for (Film film : films) { ... }`. Dedans, une seule ligne : `total = total + ...`, "
     "avec la durée du film.",
     "int total = 0;\nfor (Film film : films) {\n    total = total + film.____();\n}\nreturn total;"),

    (13, "Le texte du programme", 7,
     "le `toString` de `ListeDAttente`.",
     "Le programme dispose d'une méthode `toString` qui retourne une String contenant le nombre de films, "
     "puis un film par ligne :\n\n```text\nProgramme : 2 films\nLe Roi lion - 88 min - animation\n"
     "Intouchables - 112 min - comédie\n```",
     "Décommente les 2 lignes, remplace le `____`, supprime le `return \"\";`, et écris la boucle entre les deux. "
     "Pour passer à la ligne dans un texte, on écrit `\"\\n\"`.",
     "Le trou : le nombre de films (étape 7). La boucle a la même forme qu'à l'étape 12, mais c'est `texte` qui "
     "grossit au lieu de `total`. `texte + film` appelle tout seul le `toString` du film (étape 4).",
     "String texte = \"Programme : \" + films.____() + \" films\";\nfor (Film film : films) {\n"
     "    texte = texte + \"\\n\" + ____;\n}\nreturn texte;"),

    (14, "Le programme dans App", 3,
     "les deux lignes `programme.ajouterFilm(...)` et `System.out.println(roiLion);`.",
     "Dans `App`, ajoutez « Le Voyage de Chihiro » au programme, puis affichez le programme.",
     "Deux lignes. On affiche un programme exactement comme un film : `println` appelle son `toString` (étape 13).",
     "Le film s'appelle `chihiro` (étape 5), le programme s'appelle `programme`.",
     "programme.____(chihiro);\nSystem.out.println(____);",
     "Lance `App` : tu dois voir `Programme : 3 films`, les trois films, puis `Durée totale : 325 min`."),

    ("TP_LIST", None),

    ("Partie 3 · Les séances et la caisse", "Trois classes : `metier/Seance.java`, `metier/Cinema.java` et "
     "`service/Caissier.java`. C'est la forme du TP04 : des objets dans des objets, et un service qui reçoit le "
     "cinéma en paramètre. Environ 43 minutes."),

    (15, "Une séance a un film", 4,
     "l'attribut `places` et la ligne `this.places = places;`, juste au-dessus des TODO.",
     "Une `Seance` a un film (`film`) et un nombre de places libres (`places`).",
     "Les places sont déjà faites. Fais pareil pour le film : son type est `Film`, ta classe de la partie 1. Un "
     "attribut peut avoir pour type une de tes classes, exactement comme `String`. Pas besoin d'`import` : `Film` et "
     "`Seance` sont dans le même package, `metier`.",
     "Même forme qu'aux étapes 1 et 2 : seul le type change. Doc : section 11 (l'objet rangé dans la séance est "
     "le film lui-même, pas une copie).",
     "private ____ film;\n\nthis.____ = ____;"),

    (16, "getFilm", 2,
     "`getPlaces()`, juste au-dessus.",
     "On doit pouvoir obtenir le film d'une séance.",
     "Un getter, comme à l'étape 3. Ensuite on pourra enchaîner : `seance.getFilm().getTitre()` donne le titre du "
     "film de la séance.",
     "`getPlaces()` fait `return places;`. Doc : section 8.",
     "return ____;"),

    (17, "Réserver des places", 5,
     "dans `ListeDAttente.java`, `contientPrenomCommencantPar` : un `if` qui renvoie `true`, et `return false;` "
     "après.",
     "Une séance permet de réserver un nombre de places. La réservation n'a lieu que s'il reste assez de places ; "
     "la méthode retourne `true` si la réservation a eu lieu, `false` sinon.",
     "S'il reste au moins `nombre` places : on enlève `nombre` aux places, et on renvoie `true`. Sinon on ne touche "
     "à rien, et on renvoie `false` (cette ligne est déjà là, en bas). Décommente les 4 lignes et remplace les deux "
     "`____`.",
     "Trou 1 : ce qu'on compare aux places. Trou 2 : les places moins le nombre réservé. `>=` veut dire « supérieur "
     "ou égal » : s'il reste 4 places, on peut en réserver 4.",
     "if (places >= nombre) {\n    places = places - ____;\n    return true;\n}\nreturn false;"),

    (18, "La liste des séances", 3,
     "ton `Programme` de l'étape 6.",
     "Le `Cinema` est composé d'une liste de séances (`seances`).",
     "Exactement l'étape 6, dans `Cinema.java`, avec `Seance` à la place de `Film`.",
     "Une déclaration en haut, une création dans le constructeur. Doc : section 10.",
     "private List<____> seances;\n\nseances = new ____<>();"),

    (19, "Ajouter et lire les séances", 3,
     "`ajouterFilm` de ton `Programme` (étape 7), et `getPlaces()` de `Seance` pour le getter.",
     "On peut ajouter une séance au cinéma, et obtenir la liste de ses séances.",
     "`ajouterSeance` : comme `ajouterFilm`. `getSeances` : un getter qui renvoie la liste entière. Le "
     "`Caissier` en aura besoin à l'étape 20 : il est dans une autre classe, il ne peut pas toucher l'attribut "
     "`private` du cinéma, alors il demande la liste par ce getter.",
     "Doc : section 8, exemple 1 (`getCatalogue()` dans le TP04, c'est ce getter-là).",
     "seances.____(seance);\n\nreturn ____;"),

    (20, "Trouver la séance d'un film", 7,
     "`contientTitre` de ton `Programme` (étape 9).",
     "Le `Caissier` peut retrouver la séance d'un film à partir de son titre. La méthode prend en paramètre le "
     "titre et le `Cinema`, et retourne la séance, ou `null` s'il n'y en a pas.",
     "Le caissier n'a pas les séances : c'est le cinéma qui les a. Il reçoit donc le cinéma en paramètre, et lui "
     "demande sa liste avec le getter de l'étape 19. Ensuite, c'est l'étape 9, sauf qu'on renvoie la séance "
     "trouvée au lieu de `true`. Décommente, puis remplace les trois `____`.",
     "Trou 1 : la méthode du cinéma qui donne les séances. Trou 2 : la méthode du film qui donne le titre. Trou 3 : "
     "ce qu'on a trouvé. Doc : section 7 (pourquoi le service reçoit l'objet en paramètre).",
     "for (Seance seance : cinema.____()) {\n    if (seance.getFilm().____().equals(titre)) {\n"
     "        return ____;\n    }\n}\nreturn null;"),

    (21, "Le film est-il disponible ?", 3,
     "`estVide()` dans `ListeDAttente.java` : une ligne qui réutilise une autre méthode de la même classe.",
     "Le `Caissier` peut indiquer si un film a une séance, à partir de son titre.",
     "Pas besoin d'une deuxième boucle : `seanceDuFilm` (étape 20) fait déjà la recherche. Le film est "
     "disponible si elle ne renvoie pas `null`. Une seule ligne, à la place du `return false;`.",
     "Dans la même classe, on appelle une méthode par son nom, sans rien devant : `seanceDuFilm(titre, cinema)`. "
     "« Différent de » s'écrit `!=`. Doc : section 7.",
     "return seanceDuFilm(____, ____) != null;"),

    (22, "Vendre des places", 6,
     "`filmDisponible` (étape 21) pour l'appel à `seanceDuFilm`, et `reserver` (étape 17).",
     "Le `Caissier` peut vendre un nombre de places pour un film. La vente n'a lieu que si le film a une séance et "
     "que cette séance a assez de places ; la méthode retourne `true` si la vente a eu lieu.",
     "Trois temps : trouver la séance (étape 20) ; s'il n'y en a pas, renvoyer `false` ; sinon, demander à la "
     "séance de réserver (étape 17), et renvoyer sa réponse. Décommente les 5 lignes, remplace les `____`, et "
     "supprime le dernier `return false;`.",
     "Trous 1 et 2 : les deux valeurs que `vendre` a reçues et dont `seanceDuFilm` a besoin. Trou 3 : on demande à "
     "`seance` de réserver `nombre` places ; `reserver` renvoie déjà `true` ou `false`.",
     "Seance seance = seanceDuFilm(titre, cinema);\nif (seance == null) {\n    return false;\n}\n"
     "return seance.____(nombre);",
     "Lance `App` : tu dois voir `Intouchables disponible : true`, une vente à `true`, puis deux à `false` (plus "
     "assez de places, puis un film sans séance)."),

    (23, "La marche vers le TP", 10,
     "`dureeTotale` de ton `Programme` (étape 12).",
     "Le `Cinema` dispose d'une méthode `placesRestantes` qui retourne le nombre total de places encore libres, "
     "toutes séances confondues.",
     "Cette fois, tu écris **tout**, la première ligne de la méthode comprise : c'est ce que le TP te demandera. "
     "Elle s'appelle `placesRestantes`, elle est `public`, ne reçoit rien, et renvoie un `int`. Écris-la à "
     "l'endroit du TODO, dans `Cinema.java`. Son corps a la forme de `dureeTotale`, avec les séances et "
     "`getPlaces()`. Ensuite, dans `App.java`, décommente la ligne marquée « étape 23 ».\n\n"
     "Pourquoi cette ligne de `App` était en commentaire : elle appelle `placesRestantes`, qui n'existait pas. "
     "C'est pour cette raison que l'`App` du TP est rouge au départ : il appelle des méthodes que tu n'as pas encore "
     "écrites. Le rouge disparaît au fur et à mesure que tu les écris.",
     "La première ligne : `public` + le type renvoyé + le nom + `()` + `{`. Puis les lignes de `dureeTotale`. "
     "Doc : section 13 (comment se lit une méthode).",
     "public int placesRestantes() {\n    int total = 0;\n    for (Seance seance : ____) {\n"
     "        total = total + seance.____();\n    }\n    return total;\n}",
     "Lance `App` : la dernière ligne est `Places restantes : 51`."),

    ("TP04", None),
]

TETE = r'''# Le cinéma : un TP plus facile, pour arriver au TP04

Un seul projet, 23 petites étapes, environ 1 h 45 en tout. Les étapes 1 à 14 ont la forme du TP-List, les étapes 15 à 23 celle du TP04.

## Ce qui est plus facile que dans le TP

- **Tout existe déjà** : les dossiers, les packages, les fichiers, les classes, et toutes les méthodes avec leur première ligne. Tu ne crées rien.
- **Tout compile dès le départ** : rien de rouge, `App` se lance à chaque étape.
- **L'endroit où écrire est marqué** dans le fichier, par un commentaire `// TODO étape N`.
- **Chaque étape a un modèle déjà écrit** dans le projet, de la même forme. Le README dit lequel.
- **Les syntaxes nouvelles arrivent d'abord en lignes à trous** (`____`), déjà écrites en commentaire : tu décommentes et tu remplis.
- Une seule étape, la dernière, te fait écrire une méthode entière seul : c'est la marche vers le TP.

Le fichier `CONTROLE-QUALITE.md` donne les critères fixés avant d'écrire ce TP, et la vérification de chacun.

## Comment avancer

1. Lis l'étape ci-dessous : **Où**, **Modèle**, le sujet (encadré, écrit comme dans le TP), puis **En clair**.
2. Va à l'endroit marqué : `Ctrl+Maj+F`, tape par exemple `TODO étape 7`, puis clique sur le résultat. Ou ouvre le fichier indiqué dans l'Explorateur (à gauche).
3. Écris à la place du TODO. Tu peux effacer le commentaire `// TODO` une fois l'étape faite.
4. Lance les tests de l'étape : dans la barre de gauche, clique sur l'icône **Test** (une fiole), puis sur ▶ à côté de « Étape N ». Une coche verte : passe à la suivante. Une croix rouge : clique sur le test, le message dit dans quel fichier, à quel TODO, et quoi faire.
5. De temps en temps, lance tous les tests (▶ tout en haut de l'onglet Test) : les étapes déjà faites restent vertes, les suivantes sont rouges. C'est normal.
6. Bloqué ? Dans l'ordre : l'**Indice**, puis l'**Aide** (les lignes à trous), et seulement après le **Corrigé**. Chaque aide est repliée : clique sur son titre pour l'ouvrir.

Ne modifie rien dans le dossier `test`, ni dans `ListeDAttente.java` (c'est le modèle).

## Installer (une seule fois)

Si tu as déjà fait le bistrot sur ce PC, Java et l'extension Java de VS Code sont déjà installés : vérifie quand même les deux commandes `--version` ci-dessous, puis passe à « Copier et ouvrir ».

**Dans Ubuntu (WSL).** Vérifie Java :

```bash
java --version
javac --version
```

Les deux doivent afficher 11 ou plus. Si l'un répond `command not found` :

```bash
sudo apt update
sudo apt install -y openjdk-21-jdk
```

Puis relance les deux commandes `--version`.

**Copier et ouvrir.** Vérifie `unzip` avec `unzip -v | head -n 1`. S'il répond `command not found` : `sudo apt install -y unzip`. Le zip est dans les Téléchargements de Windows. Si `ls` affiche un autre nom (par exemple `cinema (1).zip`), utilise ce nom-là, entre guillemets, dans la commande `unzip` :

```bash
ls /mnt/c/Users/maxym/Downloads/cinema*.zip
mkdir -p ~/entrainement/java
cd ~/entrainement/java
unzip /mnt/c/Users/maxym/Downloads/cinema.zip
cd cinema
ls
code .
```

Le `ls` doit afficher `CONTROLE-QUALITE.md  README.md  lib  src  test  tester.sh`. Si `unzip` demande `replace ...?`, c'est qu'un dossier `cinema` existe déjà : réponds `N`, puis renomme l'ancien avec `mv ~/entrainement/java/cinema ~/entrainement/java/cinema-ancien` et recommence le `unzip`.

**Dans VS Code :**

- En bas à gauche, tu dois voir `WSL: Ubuntu`.
- S'il demande « Faites-vous confiance aux auteurs des fichiers de ce dossier ? », réponds **Oui, je fais confiance aux auteurs**.
- Panneau Extensions (`Ctrl+Maj+X`) : **Extension Pack for Java** (Microsoft) doit être installé. S'il affiche **Install in WSL: Ubuntu**, clique dessus. Ce pack contient le **Test Runner for Java**.
- Attends `Java: Ready` dans la barre du bas (jusqu'à une minute la première fois).
- Ouvre `App.java` et clique sur **Run** au-dessus de `main` : il s'affiche déjà quelque chose, puisque tout compile.
- Ouvre l'onglet **Test** (la fiole) : tu dois voir « Étape 01 · Les attributs duree et genre » jusqu'à « Étape 23 · La marche vers le TP ». Si tu les lances maintenant, elles échouent toutes : c'est normal, tu n'as encore rien écrit.

**Si l'onglet Test reste vide :**

1. Vérifie `Java: Ready` en bas.
2. Dans l'Explorateur, la section **JAVA PROJECTS** doit afficher le projet `cinema` et, sous *Referenced Libraries*, le fichier `junit-platform-console-standalone.jar`. Il est fourni dans le dossier `lib`.
3. `Ctrl+Maj+P`, tape `Java: Clean Java Language Server Workspace`, valide, puis choisis **Restart and delete**.

**Si une fenêtre dit que le projet contient des erreurs (« Build failed », « errors exist »),** c'est que des lignes à trous ont été décommentées sans être remplies : remplis les `____`. Tu peux aussi cliquer sur **Proceed** : les tests tournent quand même et disent ce qui ne compile pas.

**Sans VS Code, dans un terminal Ubuntu,** depuis le dossier `cinema` : `bash tester.sh 7` lance les tests de l'étape 7, `bash tester.sh tout` lance toutes les étapes, `bash tester.sh app` lance `App`.

'''

TP_LIST = r'''---

**→ Refais maintenant le TP-List (la boîte à livres).** Ce sont les mêmes gestes ; à côté de chaque morceau, l'étape du cinéma qui a la même forme :

| TP-List | Cinéma |
| --- | --- |
| `Livre` : attributs, constructeur, getters, `toString` | étapes 1 à 4 |
| `App` : créer un livre et l'afficher | étape 5 |
| l'attribut `stock` et le constructeur de `Boite` | étape 6 |
| `ajouterLivre`, `obtenirNombreDeLivre` | étape 7 |
| `contientLivre` | étape 8 |
| `retirerLivreParIsbn` | étape 10 |
| `obtenirLivresParGenre` | étape 11 |
| `toString` de `Boite` | étape 13 |
| `App` : ajouter les livres à la boîte et l'afficher | étape 14 |

Ce que le TP-List demande en plus : écrire toi-même la première ligne de chaque méthode, d'après le README (doc, section 6). La partie « sans doublon » est pour aller plus loin : doc, section 10.

---
'''

TP04 = r'''---

**→ Refais maintenant le TP04 (la pâtisserie).** Commence par mettre chaque fichier dans le bon package (doc, section 9), puis avance classe par classe, dans le même ordre que le cinéma :

| Cinéma | TP04 (MIAM) |
| --- | --- |
| `Film` : attributs, constructeur, getters (étapes 1 à 3) | `Ingredient` (nom, allergene ; le getter d'un `boolean` s'appelle `isAllergene`) |
| `Seance` : un objet et un nombre (étapes 15 et 16) | `LigneCommande` : un `Gateau` et une quantité |
| `Programme` : une liste dans un objet (étapes 6 et 7) | `Gateau` (nom, liste d'ingrédients), `Commande` (`lignesCommande`, `ajouterLigneVente`) |
| `Cinema` : liste, `ajouterSeance`, `getSeances` (étapes 18 et 19) | `Patisserie` : `catalogue`, `caisse`, `ajouterGateau`, `ajouterCommande`, et leurs getters |
| `Caissier` reçoit le cinéma en paramètre (étape 20) | `Patissier` et `Vendeur` reçoivent la pâtisserie en paramètre |
| `seanceDuFilm` + `filmDisponible` (étapes 20 et 21) | `verifierGateauDisponible` |
| `filmsDeGenre` (étape 11), en passant par la séance (étape 20) | `allergenesPourGateau` |
| `reserver` : un `if` sur un nombre (étape 17) | `Patissier.ajouterGateau` : pas plus de 10 ingrédients |
| `vendre` : chercher, vérifier, agir (étape 22) | `vendreGateaux` |
| `placesRestantes`, écrite seul (étape 23) | chaque méthode du TP04 |

Ce que le TP04 demande en plus, et que le cinéma t'a épargné : créer les fichiers dans les bons packages (doc, section 9), écrire toi-même la première ligne de chaque méthode d'après le README (doc, section 6), et faire passer `App` du rouge au vert (doc, section 5). Fais-le dans cet ordre : packages, puis classes `metier`, puis `service`. À chaque classe, regarde ce que `App` lui demande.

Quand tout le cinéma marche, `App` affiche :

```text
''' + "\n".join(projet.APP_FINALE) + r'''
```
'''


def details(resume, contenu):
    return "<details>\n<summary>" + resume + "</summary>\n\n" + contenu.strip("\n") + "\n\n</details>\n"


def code(texte):
    return "```java\n" + texte.rstrip("\n") + "\n```"


def ou(n):
    """Les fichiers de l'étape n et le nombre d'endroits marqués dans chacun."""
    compte = {}
    for chemin, _, _ in projet.morceaux_de(n):
        court = chemin.replace(projet.BASE, "")
        compte[court] = compte.get(court, 0) + 1
    morceaux = []
    for court, k in compte.items():
        morceaux.append("`" + court + "`" + (" (" + str(k) + " endroits)" if k > 1 else ""))
    return " puis ".join(morceaux) + ", au commentaire `TODO étape " + str(n) + "`"


def corrige(n):
    parties = []
    for chemin, _, apres in projet.morceaux_de(n):
        court = chemin.replace(projet.BASE, "")
        parties.append("Dans `" + court + "` :\n\n" + code(textwrap.dedent(apres).strip("\n")))
    return "\n\n".join(parties)


def construire():
    l = [TETE]
    for e in ETAPES:
        if e[0] == "TP_LIST":
            l.append(TP_LIST)
            continue
        if e[0] == "TP04":
            l.append(TP04)
            continue
        if isinstance(e[0], str):
            l.append("## " + e[0] + "\n\n" + e[1] + "\n")
            continue
        n, titre, minutes, modele, sujet, clair, indice, aide = e[:8]
        apres = e[8] if len(e) > 8 else None
        bloc = "### Étape " + str(n).zfill(2) + " · " + titre + " (" + str(minutes) + " min)\n\n"
        bloc += "**Où :** " + ou(n) + ".\n\n"
        bloc += "**Modèle :** " + modele + "\n\n"
        bloc += "\n".join(("> " + x) if x else ">" for x in sujet.split("\n")) + "\n\n"
        bloc += "**En clair :** " + clair + "\n\n"
        if apres:
            bloc += "**Pour vérifier :** " + apres + "\n\n"
        bloc += details("Indice", indice)
        bloc += "\n" + details("Aide : les lignes à trous", code(aide))
        bloc += "\n" + details("Corrigé", corrige(n))
        l.append(bloc)
    return "\n".join(l)


if __name__ == "__main__":
    print(construire())
