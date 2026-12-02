# Audit du contrôle qualité — passe 1 (avant la revue MOA)

Méthode : chaque critère de [`CONTROLE-QUALITE.md`](CONTROLE-QUALITE.md) est vérifié par un test automatique ou une mesure, **sur l'URL en ligne** `https://maximejb.github.io/java-mobile/`, en taille téléphone (375 × 740, écran tactile émulé), dans **deux moteurs** : Chrome (Blink) et **WebKit 26.6** (le moteur de Safari). Les rapports bruts sont dans `tools/rapport-*.json`.
Barème : OK = 100 %, Partiel = 50 %, KO = 0 %. Ce qui ne peut pas être vérifié ici (un vrai iPhone) est compté Partiel au mieux.

| ID | Critère (résumé) | Poids | Verdict | Preuve |
|---|---|---|---|---|
| A1 | URL simple, sans installation | 3 | OK | Site en ligne, chargé dans Chrome et WebKit |
| A2 | On écrit du code | 3 | OK | Saisie, onglets de fichiers (`Velo.java`, `AppNiveauCours.java`) |
| A3 | Vrai javac dans le navigateur | 3 | OK | `com.sun.tools.javac.Main` de la JVM CheerpJ ; erreurs réelles ; programmes exécutés |
| A4 | Vérifier : test par test, attendu/obtenu | 3 | OK | Ex 1 : 0/4 puis 4/4 ; prédiction Ex 4 exacte |
| A5 | Code libre | 3 | OK | Programme libre exécuté (modèles + plusieurs classes) |
| A6 | 40 exercices + notions dans l'ordre | 3 | OK | 40 exercices, 13 notions, 6 paliers |
| A7 | Chaque solution passe, chaque squelette échoue | 3 | OK | JDK local : 40/40 ; navigateur (en ligne) : 38/38 exercices à code (solution, squelette, erreur fréquente), les 2 prédictions vérifiées en local |
| A8 | Erreurs lisibles, ligne marquée | 2 | OK | Fichier + ligne + explication FR + ligne en rouge dans la gouttière + « Aller à la ligne » |
| A9 | Aide graduée | 2 | OK | Indice → décomposition → erreur fréquente → solution (avec confirmation) |
| A10 | Code et progression sauvegardés | 2 | OK | Code retrouvé après rechargement, exercice marqué réussi |
| A11 | Scanner en code libre | 1 | OK | `Salut Nas : 42` avec l'entrée fournie |
| B1 | 375 px sans défilement horizontal | 3 | OK | `scrollWidth = 375` sur liste, exercice, code libre (2 moteurs) |
| B2 | Clavier : pas de majuscule/correction auto, pas de zoom | 3 | OK | `autocapitalize/autocorrect/spellcheck` désactivés, police 16 px, `maximum-scale=1` |
| B3 | Barre de symboles qui garde le clavier | 3 | **Partiel** | Insertion et focus conservé vérifiés en émulation (2 moteurs) ; position au-dessus du vrai clavier iOS non vérifiable sans iPhone |
| B4 | Indentation automatique, `}` désindente | 2 | OK | 2 moteurs (un bug de double retour à la ligne propre à WebKit a été trouvé et corrigé) |
| B5 | Java se prépare en arrière-plan, état visible | 2 | OK | Pastille « Java se prépare… N s » puis « Java prêt » (13 à 16 s sur ce serveur) |
| B6 | Vérifier < 10 s une fois Java prêt | 2 | OK | Médiane 5,9 à 6,3 s, maximum 7,1 s (38 exercices) ; un iPhone peut être plus lent |
| B7 | Boucle infinie : arrêt + message | 2 | **Partiel** | Arrêt automatique et message clair, mais la page ne répond plus pendant environ 5 s (la JVM tourne sur le fil principal du navigateur) |
| B8 | Navigation simple, reprise | 2 | OK | Précédent/suivant, « Reprendre », retour arrière du navigateur (ancres) |
| B9 | Confirmation avant action destructrice | 1 | OK | Réinitialiser, voir la solution, remplacer le code |
| B10 | Français, erreurs Java expliquées | 2 | OK | Plus de 30 messages de javac et 8 exceptions expliqués ; textes du cours adaptés à l'app |
| C1 | Java 11 | 2 | OK | `java.version = 11.0.33` ; `List.of`, `String.repeat` disponibles |
| C2 | Pas de cache de classe | 3 | OK | Trois vérifications successives, trois résultats différents |
| C3 | Accents | 1 | OK | `é à ç` corrects en entrée et en sortie |
| C4 | Exception rapportée proprement | 2 | OK | NullPointerException expliquée, sans trace brute |
| C5 | Fonctionne sous `/java-mobile/` | 2 | OK | Tous les tests tournent sur l'URL en ligne |
| C6 | Rien n'est envoyé | 1 | OK | Le code ne fait aucun appel réseau sauf charger ses propres fichiers et le moteur CheerpJ |
| D1 | En ligne et testé de bout en bout | 3 | OK | Chrome : 32/32 contrôles ; WebKit : 32/32 ; 38 exercices en ligne |
| D2 | Mode d'emploi + README | 1 | OK | Fenêtre de bienvenue, page « Mémo & aide », README |
| D3 | Limites écrites | 1 | OK | Section ci-dessous |

**Note passe 1 : 63,5 / 66 = 96 %** (B3 et B7 partiels).

## Limites connues
- **Pas testé sur un vrai iPhone.** WebKit 26.6 est le moteur de Safari, mais le clavier logiciel, la barre de symboles au-dessus du clavier et les performances réelles ne peuvent être vérifiés qu'en main.
- **Premier chargement** : la JVM se télécharge (plusieurs dizaines de Mo, puis mise en cache). 13 à 16 s ici ; sur 4G et sur un téléphone, compter davantage.
- **Boucle infinie** : arrêtée au bout de 3 s (tests) ou 5 s (code libre), mais l'app est figée pendant ce temps.
- Les messages de javac sont en anglais à l'origine : l'app les explique en français pour les cas courants, et affiche le message exact à côté.
- CheerpJ est gratuit pour un usage personnel ; l'app dépend de son serveur pour charger la JVM.
