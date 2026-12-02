# Audit du contrôle qualité

Méthode : chaque critère de [`CONTROLE-QUALITE.md`](CONTROLE-QUALITE.md) est vérifié par un test automatique ou une mesure, **sur l'URL en ligne** `https://maximejb.github.io/java-mobile/`, en taille téléphone (375 × 740, écran tactile émulé), dans **deux moteurs** : Chrome (Blink) et **WebKit 26.6** (le moteur de Safari). Script : `tools/test_navigateur.py` ; rapports bruts : `tools/rapport-*.json`.
Barème : OK = 100 %, Partiel = 50 %, KO = 0 %. Ce qui ne peut pas être vérifié ici (un vrai iPhone) est compté Partiel au mieux.

## Historique des notes
| Passe | Note | Commentaire |
|---|---|---|
| 1 — auto-audit | 63,5 / 66 = 96 % | B3 et B7 partiels |
| Revue MOA | 61,5 / 66 = 93 % (et 72/100 contre la demande) | La MOA a trouvé que certaines boucles infinies figeaient l'app pour de bon (B7 → KO) et que plusieurs messages d'erreur trompaient un débutant (B10 → Partiel) |
| **2 — après corrections** | **62,5 / 66 = 95 %** | B3, B6 et B7 partiels (détail ci-dessous) |

## Passe 2 : critère par critère
| ID | Critère (résumé) | Poids | Verdict | Preuve |
|---|---|---|---|---|
| A1 | URL simple, sans installation | 3 | OK | Site en ligne, testé dans Chrome et WebKit |
| A2 | On écrit du code | 3 | OK | Saisie, onglets de fichiers |
| A3 | Vrai javac dans le navigateur | 3 | OK | `com.sun.tools.javac.Main` de la JVM CheerpJ |
| A4 | Vérifier : test par test, attendu/obtenu | 3 | OK | Ex 1 : erreur, puis 0/4, puis 4/4 ; prédictions Ex 4 et Ex 23 |
| A5 | Code libre | 3 | OK | Un ou plusieurs fichiers (onglets « + Fichier »), modèles |
| A6 | 40 exercices + notions dans l'ordre | 3 | OK | 40 exercices, 13 notions, 6 paliers |
| A7 | Chaque solution passe, chaque squelette échoue | 3 | OK | JDK local 40/40 ; navigateur en ligne 38/38 après les corrections (solution, squelette, erreur fréquente) |
| A8 | Erreurs lisibles, ligne marquée | 2 | OK | Fichier, ligne, explication FR, **la ligne telle que tu l'as écrite**, numéro en rouge, « Aller à la ligne » |
| A9 | Aide graduée | 2 | OK | Indice → décomposition → erreur fréquente → solution (avec confirmation) |
| A10 | Code et progression sauvegardés | 2 | OK | Rechargement : code et progression retrouvés |
| A11 | Scanner en code libre | 1 | OK | `Salut Nas : 42` |
| B1 | 375 px sans défilement horizontal | 3 | OK | `scrollWidth = 375` (liste, exercice, code libre, 2 moteurs) |
| B2 | Clavier sans correction, pas de zoom | 3 | OK | Attributs désactivés, 16 px, `maximum-scale=1` |
| B3 | Barre de symboles qui garde le clavier | 3 | **Partiel** | Vérifié en émulation (2 moteurs) ; impossible à vérifier sur un vrai clavier iOS ici |
| B4 | Indentation automatique | 2 | OK | 2 moteurs (bug WebKit trouvé et corrigé en passe 1) |
| B5 | Java se prépare en arrière-plan | 2 | OK | Pastille « Java se prépare… N s » puis « Java prêt » (14 à 17 s ici) |
| B6 | Vérifier < 10 s une fois Java prêt | 2 | **Partiel** | Chrome : médiane 5,5 à 5,8 s, maximum 7,5 s. WebKit : médiane 7,7 s, mais un cas à 10,1 s mesuré par la MOA |
| B7 | Boucle infinie : arrêt + message | 2 | **Partiel** | Toutes les formes testées sont arrêtées (`while (…);`, boucle sans accolades, `println` sans fin) avec le message **en premier** ; mais l'app reste figée 2,5 s (tests) à 4 s (code libre) le temps de l'arrêt |
| B8 | Navigation simple, reprise | 2 | OK | Précédent/suivant, « Reprendre », retour arrière, position gardée dans la liste |
| B9 | Confirmation avant action destructrice | 1 | OK | Réinitialiser, solution, remplacer, supprimer un fichier |
| B10 | Français, erreurs expliquées | 2 | OK | Messages ciblés vérifiés : oubli de `new`, constructeur avec `void`, `length` sans `()`, méthode sans `()`, majuscules (`getprix`, `string`), `;`, `}`, `private`… |
| C1 | Java 11 | 2 | OK | `java.version = 11.0.33` |
| C2 | Pas de cache de classe | 3 | OK | Contrôle réel (plus codé en dur) : compilation → échec → réussite |
| C3 | Accents | 1 | OK | `é à ç` |
| C4 | Exception rapportée proprement | 2 | OK | NullPointerException expliquée, sans trace brute |
| C5 | Fonctionne sous `/java-mobile/` | 2 | OK | Tout est testé sur l'URL en ligne |
| C6 | Rien n'est envoyé | 1 | OK | Aucun appel réseau sauf les fichiers de l'app et le moteur CheerpJ |
| D1 | En ligne et testé de bout en bout | 3 | OK | Chrome 47/47, WebKit 47/47, 38/38 exercices |
| D2 | Mode d'emploi + README | 1 | OK | Bienvenue, « Mémo & aide », README |
| D3 | Limites écrites | 1 | OK | Ci-dessous |

## Propositions de la MOA : décision pour chacune
Jugées contre ta demande : s'entraîner sur mobile, écrire du code, compiler, vérifier si c'est bon, écrire du code libre, sans friction.

| # | Proposition | Décision | Pourquoi / preuve |
|---|---|---|---|
| 1 | Garde-fou sur toutes les boucles | **Faite** | Seul bloquant (« tout doit marcher »). Le garde-fou est maintenant dans la condition : `while (_G.c() && (…))`. Tests M1, M11 |
| 2 | Limiter la sortie, message en premier | **Faite** | Sortie coupée à 60 000 caractères, explication au-dessus. Test M2 (sans plantage d'onglet) |
| 3 | Messages ciblés pour les erreurs de classes | **Faite** | Ce sont exactement tes difficultés du moment. Tests M4, M5, M6, M7, M10 |
| 4 | Montrer la bonne ligne | **Faite en partie** | La ligne affichée est la tienne, sans le garde-fou (test M5). Le numéro de ligne d'une exception à l'exécution reste indisponible : la JVM du navigateur ne le fournit pas |
| 5 | Ligne `package` en code libre | **Faite** | Copier-coller depuis VS Code. Test M3 |
| 6 | Exercice vide : message doux, cartes dédoublonnées | **Faite** | Moins de découragement. Test M9 |
| 7 | Éditeur lisible | **Faite** | Bouton « Lignes entières / Lignes coupées », boutons A−/A+ au-dessus de l'éditeur, marge plus étroite. En mode « coupées », les numéros de ligne sont masqués (sinon ils seraient faux). Test M14 |
| 8 | Notions adaptées à ta façon d'apprendre | **Faite** | « En bref » en 1–2 lignes, explication complète repliée, **3 à 5 exemples exécutables par notion** (28 de plus, tous vérifiés), exemples en **deux fichiers** (`App.java` + `Livre.java`, `App.java` + `Compte.java`), `Livre livre = new Livre("Dune")` expliqué mot à mot, « Quand écrire un getter ou un setter ? ». Tests M12, M13 |
| 9 | Code libre multi-fichiers | **Faite** | Pratiquer l'imbrication des classes. Onglets, « + Fichier », suppression avec confirmation. Test M8 |
| 10 | Petits correctifs d'interface | **Faite** | Flèches sur les blocs repliables (M15), « Précision » et « Pour aller plus loin » affichés, note sur l'absence du palier 4, position gardée dans la liste |
| — | Contrôle C2 codé en dur | **Corrigé** | Vérifie maintenant la séquence réelle |
| — | Temps d'attente (constat 8) | **Non traité** | Pas de gain rapide : c'est le temps de javac dans la JVM du navigateur. Documenté |

## Limites connues
- **Pas testé sur un vrai iPhone.** WebKit 26.6 est le moteur de Safari, mais le clavier logiciel, la position de la barre de symboles au-dessus du clavier et la vitesse réelle ne se vérifient qu'en main. Un iPhone sera probablement plus lent qu'un ordinateur.
- **Premier chargement** : la JVM se télécharge (plusieurs dizaines de Mo, puis mise en cache). Java est prêt en 14 à 17 s ici ; sur 4G et sur un téléphone, compte davantage. À chaque réouverture de l'app, Java se prépare de nouveau (environ 12 s ici).
- **Boucle infinie** : arrêtée au bout de 2,5 s (tests) ou 4 s (code libre), mais l'app est figée pendant ce temps. Une boucle `while (true) instruction;` **sans accolades** n'est pas surveillée (cas rare : `while (true) { … }` l'est).
- **Exceptions** : le type et l'explication sont donnés, mais pas le numéro de ligne (non fourni par la JVM du navigateur).
- Les messages de javac sont en anglais à l'origine : l'app les explique en français pour les cas courants et garde le message exact à côté.
- CheerpJ est gratuit pour un usage personnel ; l'app dépend de son serveur pour charger la JVM.

---

# Lot 3 (2 décembre) : tous les cours et le menu

Demande : importer tous les exercices générés sans déranger le travail en cours (série 4), avec un menu pour choisir le cours, sans friction ; puis revue par la MOA.

## Ce qui a été fait
- **7 cours** : séries 1 à 6 (240 exercices, 76 notions) et « Le cinéma » (23 étapes, tests JUnit 5). Menu `#cours` (en-tête « Java · Série 4 ▾ » et carte « Changer de cours › »).
- **Série 4 intacte** : mêmes ids, squelettes et noms de fichiers ; mêmes clés de stockage (`jm1:code:exNN`, `jm1:etat`, `jm1:dernier`, `jm1:aide:exNN`) et mêmes liens (`#ex05`) ; la série 4 reste le cours ouvert par défaut. Seule différence dans ses données : `Tests extends jm.Verif` (la bibliothèque a maintenant un package).
- Moteur : packages et sous-packages (séries 5 et 6), deux classes du même nom dans deux packages (`jm.Javac`), `assertArrayEquals`, `source()`/`fichier()`, mini JUnit 5 pour le cinéma, 3 essais pour charger la bibliothèque.

## Note du lot E (critères ajoutés au contrôle qualité)
| ID | Critère | Poids | Verdict | Preuve |
|---|---|---|---|---|
| E1 | Tous les cours importés | 3 | OK | 6 × 40 exercices, 76 notions, 23 étapes |
| E2 | Série 4 intacte | 3 | OK | Comparaison des données avant/après (0 différence hors `jm.Verif`) ; tests K4, K9, K10 |
| E3 | Menu en un appui, avec progression | 3 | OK | Test K1 (7 cours, 375 px), K2 |
| E4 | Progressions séparées, effacement par cours | 2 | OK | Tests K4, K9 |
| E5 | Solutions qui passent, squelettes qui échouent, partout | 3 | OK | JDK local : 240/240 (dont 6 marqués Java 14/15), notions 76/76, cinéma 23/23 ; navigateur en ligne : Chrome, tous les exercices à code de chaque cours (solution passe, squelette et erreur fréquente échouent) : série 1 38/38, série 2 35/35, série 3 37/37, série 4 38/38, série 5 39/39, série 6 39/39, cinéma 23/23 ; WebKit : cinéma 23/23, série 5 10/10 (dont les deux classes du même nom) |
| E6 | Projet guidé faisable sur téléphone | 2 | OK | Tests K5, K6, K7, K11, K12 (touche `//`), consignes sans PC |
| E7 | Java 14/15 signalé sans bloquer | 1 | OK | Test K8 ; exercices hors du total (série 2 : 37, série 3 : 39) |
| | **Total** | **17** | **17 / 17** | |

Contrôles navigateur du lot (menu, cours, cinéma) : Chrome 14/14 et WebKit 14/14 ; régression de la série 4 : Chrome 57/57 et WebKit 57/57.

## Revue MOA : décisions
La MOA a donné **6/10 en « sans friction »** sur la première version. Décisions, jugées contre la demande :

| # | Proposition | Décision | Pourquoi / preuve |
|---|---|---|---|
| 1 | Cinéma : « rien écrit » alors que le code est écrit sous le TODO | **Faite** | Bloquant. « Intact » compare maintenant le TODO et les lignes autour ; le corrigé ne s'ajoute plus à côté du code. Test K11 |
| 2 | Série 1 ex 2 et 5 : code faux exprès bloqué par « rien écrit » | **Faite** | Bloquant. Ces exercices sont compilés dès le premier « Vérifier ». Test K13 |
| 3 | Consignes impossibles sur iPhone (`Ctrl+:`, « Fractionner à droite », décommenter 35 lignes) | **Faite** | Touche `//` dans la barre de symboles (commenter/décommenter), consignes réécrites. Test K12 |
| 4 | Renvois à une « Doc » absente | **Faite** | Les renvois sont retirés, l'explication qu'ils contenaient est gardée ; « (voir le README) » → « (voir la consigne de l'étape 23) » |
| 5 | Le modèle est dans un autre onglet | **Faite** | La méthode jumelle de `ListeDAttente` est affichée dans l'étape (11 étapes). Test K12 |
| 6 | Trouver l'endroit où écrire | **Faite en partie** | Bouton « Aller au TODO › », onglet de l'étape visible. Pas de défilement automatique à l'ouverture (il cacherait le sujet) |
| 7 | Notions des séries 1–3 et 5–6 sans « En bref » ni exemples en plus | **Faite en partie** | L'explication est ouverte quand il n'y a pas d'« En bref ». Écrire un « En bref » et 2 exemples pour 63 notions est un gros travail : proposé à Nas, pas fait |
| 8 | Java 14/15 : exemples non exécutables, progression bloquée | **Faite** | Exemples en lecture seule, version Java 11 de l'exemple N1 (série 3), exercices hors du total. Passer à Java 17 : non (le cours est Java 11, tout serait à revérifier) |
| 9 | Consignes encore écrites pour le terminal | **Faite** | Série 1 ex 8, série 5 N1 |
| 10 | Textes faux sur les fichiers en lecture seule | **Faite** | « Classe fournie… Ton travail est dans les onglets sans 🔒 » ; « rien écrit » vise le bon fichier |
| 11 | Menu : le projet guidé caché, « en cours » ambigu | **Faite en partie** | Description du projet, « ouvert ». L'ordre reste séries puis projet (la série 4 ouverte reste visible sans défiler) |
| 12 | Mémo & aide du cinéma | **Faite** | Texte propre au projet |
| 13 | Durées affichées | **Faite** | Retirées de la liste, des titres et des intros |
| 14 | Mise à jour après publication (cache) | **Faite** | `?v=` sur les fichiers de l'app et de la bibliothèque |
| 15 | Cours qui ne se charge pas : mauvais exercice affiché | **Faite** | Message d'erreur et lien vers le menu ; changement de cours rapide sans mélange (bug trouvé par les tests, corrigé) |
| 16 | Documentation et preuves | **Faite** | README, ce document, rapports à jour |

## Limites du lot
- Switch à flèches (Java 14) et blocs de texte (Java 15) : Java 11 ne les compile pas (série 2 : ex 32 à 34 et notion H2 ; série 3 : ex 3 et l'exemple de la notion N1). Ils le disent en haut de page.
- Les notions des séries 1–3, 5 et 6 ont un seul exemple chacune (pas d'« En bref ») : seule la série 4 a été enrichie.
- Toujours pas de test sur un vrai iPhone.
