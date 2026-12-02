# Contrôle qualité — java-mobile

Écrit **avant** la construction. Chaque critère a un poids (1 à 3) et une preuve attendue.
Note finale = points obtenus / points possibles (OK = 100 %, Partiel = 50 %, KO = 0 %).
« Non vérifiable ici » = compté Partiel au mieux, jamais OK.

La demande de Nas : pouvoir **s'entraîner sur mobile**, **écrire du code**, **compiler**, **vérifier si c'est bon**, **écrire du code libre** ; tout doit **marcher** et être **sans friction** ; contenu = **Série 4 (les classes)**.

## A. Ce que la demande exige (fonctionnel)

| ID | Critère | Poids | Preuve attendue |
|---|---|---|---|
| A1 | L'app s'ouvre par une simple URL (GitHub Pages), sans installation, sans compte | 3 | URL en ligne chargée dans un navigateur headless |
| A2 | On écrit du code dans un éditeur (pas un QCM) | 3 | Saisie testée dans la page |
| A3 | Le code est **vraiment compilé** par un compilateur Java (javac), dans le navigateur | 3 | Erreur de compilation réelle affichée, programme réel exécuté |
| A4 | Bouton « Vérifier » : tests automatiques, résultat test par test (✅/❌), attendu vs obtenu | 3 | Exercice raté puis réussi en headless |
| A5 | Mode **Code libre** : écrire n'importe quel programme, l'exécuter, voir la sortie | 3 | Programme libre exécuté en headless |
| A6 | Les **40 exercices** de la Série 4 sont présents, dans l'ordre des paliers, avec leurs notions | 3 | Compte des exercices et des notions |
| A7 | Pour **chaque** exercice : la solution passe tous les tests, le squelette de départ ne passe pas | 3 | Script de vérification automatique sur les 40 |
| A8 | Erreurs de compilation lisibles : fichier, ligne, message, ligne surlignée dans l'éditeur | 2 | Capture d'une erreur en headless |
| A9 | Aide graduée : indice, puis décomposition, puis erreur fréquente, puis solution (sur demande) | 2 | Présence dans chaque exercice |
| A10 | La progression et le code tapé sont sauvegardés (fermer Safari ne fait rien perdre) | 2 | Rechargement de page en headless |
| A11 | `Scanner` utilisable en code libre (zone « Entrée ») | 1 | Programme avec Scanner exécuté |

## B. Sans friction (mobile)

| ID | Critère | Poids | Preuve attendue |
|---|---|---|---|
| B1 | Utilisable en portrait sur un écran de 375 px : pas de défilement horizontal de la page | 3 | Mesure `scrollWidth` à 375 px |
| B2 | Clavier iPhone : pas de majuscule auto, pas de correction auto, pas de vérification orthographique, pas de zoom au focus (police ≥ 16 px) | 3 | Attributs de l'éditeur + taille de police |
| B3 | Barre de symboles au-dessus du clavier (`{ } ( ) ; " . = < > + - [ ] ! & |` et tabulation) qui ne ferme pas le clavier | 3 | Insertion testée, focus conservé (test réel sur iPhone impossible ici) |
| B4 | Indentation automatique après `{` et à la touche Entrée ; `}` désindente | 2 | Test de saisie |
| B5 | Java se prépare dès l'ouverture, en arrière-plan, avec un état visible (« Java se prépare… » → « Java prêt ») | 2 | Observation en headless |
| B6 | Temps : après préparation, « Vérifier » répond en moins de 10 s (navigateur de bureau ; l'iPhone peut être plus lent) | 2 | Mesures chronométrées |
| B7 | Une boucle infinie ne bloque pas l'app : arrêt automatique et message clair | 2 | Test boucle infinie en headless |
| B8 | Navigation simple : liste → exercice → précédent / suivant, reprise au dernier exercice ouvert | 2 | Test en headless |
| B9 | Aucune action destructrice sans confirmation (réinitialiser un exercice, voir la solution) | 1 | Test en headless |
| B10 | Tout en français, en tutoyant ; messages d'erreur Java courants expliqués en français | 2 | Relecture + traduction de 10 erreurs fréquentes |

## C. Fiabilité technique

| ID | Critère | Poids | Preuve attendue |
|---|---|---|---|
| C1 | Java 11 (comme le cours ENFiP Java SE 11) | 2 | `java.version` affiché |
| C2 | Une correction relancée utilise bien le nouveau code (pas de cache de classe) | 3 | Deux vérifications successives, résultats différents |
| C3 | Accents corrects dans le code et la sortie | 1 | Test `é à ç` |
| C4 | Une exception dans le code de l'élève est rapportée proprement (type + message), sans casser l'app | 2 | Test exception |
| C5 | Fonctionne sous le sous-chemin `/java-mobile/` de GitHub Pages | 2 | Test sur l'URL en ligne |
| C6 | Aucune donnée envoyée nulle part : tout reste dans le navigateur | 1 | Relecture du code |

## D. Livraison

| ID | Critère | Poids | Preuve attendue |
|---|---|---|---|
| D1 | En ligne sur `https://maximejb.github.io/java-mobile/` et testé de bout en bout sur cette URL | 3 | Test headless sur l'URL publique |
| D2 | Mode d'emploi court dans l'app (premier lancement) et README dans le dépôt | 1 | Fichiers présents |
| D3 | Ce qui n'a pas pu être vérifié est écrit noir sur blanc (notamment : iPhone réel) | 1 | Section « Limites » |

Total possible : A 28 + B 22 + C 11 + D 5 = **66 points**.
