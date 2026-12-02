/* java-mobile : interface (liste, exercices, notions, code libre, mémo). */
(function () {
  'use strict';

  const PREFIXE = 'jm1:';
  const S = {
    lire(cle, defaut) {
      try { const v = localStorage.getItem(PREFIXE + cle); return v === null ? defaut : JSON.parse(v); } catch (e) { return defaut; }
    },
    ecrire(cle, val) { try { localStorage.setItem(PREFIXE + cle, JSON.stringify(val)); } catch (e) { /* stockage plein ou interdit */ } },
    effacer(cle) { try { localStorage.removeItem(PREFIXE + cle); } catch (e) { /* rien */ } },
  };

  /* Les cours. La série 4 garde ses clés d'origine (jm1:code:ex05, jm1:etat…) : le travail déjà fait ne bouge pas.
     Les autres cours rangent les leurs sous un préfixe (jm1:s1/code:ex05, jm1:cinema/f:App.java…). */
  const COURS = [
    { id: 'serie1', hash: 's1', fichier: 'data/serie1.json', court: 'Série 1', titre: 'Types et opérateurs', total: 40, prefixe: 's1/' },
    { id: 'serie2', hash: 's2', fichier: 'data/serie2.json', court: 'Série 2', titre: 'Les structures de contrôle', total: 37, prefixe: 's2/' },
    { id: 'serie3', hash: 's3', fichier: 'data/serie3.json', court: 'Série 3', titre: 'La classe String', total: 39, prefixe: 's3/' },
    { id: 'serie4', hash: '', fichier: 'data/serie4.json', court: 'Série 4', titre: 'La classe en Java', total: 40, prefixe: '' },
    { id: 'serie5', hash: 's5', fichier: 'data/serie5.json', court: 'Série 5', titre: 'Les packages et les classes enveloppantes', total: 40, prefixe: 's5/' },
    { id: 'serie6', hash: 's6', fichier: 'data/serie6.json', court: 'Série 6', titre: 'Les collections et l\'architecture en couches', total: 40, prefixe: 's6/' },
    { id: 'cinema', hash: 'cinema', fichier: 'data/cinema.json', court: 'Cinéma', titre: 'Le cinéma : un projet en 23 étapes', total: 23, prefixe: 'cinema/', projet: true,
      desc: 'Un même projet qui grandit : Film, App, Programme, Séance, Caissier. Partie 1 dès maintenant (classes) ; parties 2 et 3 avec les listes (série 6).' },
  ];
  let cours = COURS.find((c) => c.id === 'serie4');
  const C = {
    lire(cle, defaut) { return S.lire(cours.prefixe + cle, defaut); },
    ecrire(cle, val) { S.ecrire(cours.prefixe + cle, val); },
    effacer(cle) { S.effacer(cours.prefixe + cle); },
  };
  /* Lien vers un exercice du cours courant (la série 4 garde ses liens d'origine : #ex05). */
  function lien(id) { return cours.hash ? cours.hash + ':' + id : id; }

  const vue = document.getElementById('vue');
  let serie = null;
  let items = [];
  let etat = {};           // id -> 'reussi' | 'essaye' | 'lu'
  const donnees = {};      // cours déjà chargés
  let minuteurSauvegarde = null;

  /* ------------------------------------------------------------ utilitaires */
  const esc = (s) => String(s == null ? '' : s).replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));

  function enLigne(t) {
    return esc(t)
      .replace(/`([^`]+)`/g, '<code>$1</code>')
      .replace(/\*\*([^*]+)\*\*/g, '<b>$1</b>');
  }

  function md(texte) {
    if (!texte) return '';
    const blocs = [];
    const t = texte.replace(/```(\w*)\n([\s\S]*?)```/g, (_, l, code) => { blocs.push(code.replace(/\n$/, '')); return `\u0000${blocs.length - 1}\u0000`; });
    let html = '';
    let liste = null;
    for (const brut of t.split('\n')) {
      const l = brut;
      const bm = l.match(/^\u0000(\d+)\u0000$/);
      if (bm) { if (liste) { html += '</ul>'; liste = null; } html += `<pre class="code">${esc(blocs[+bm[1]])}</pre>`; continue; }
      const li = l.match(/^- (\[ \] )?(.*)$/);
      if (li) {
        if (!liste) { html += '<ul>'; liste = true; }
        html += `<li>${li[1] ? '☐ ' : ''}${enLigne(li[2])}</li>`;
        continue;
      }
      if (liste) { html += '</ul>'; liste = null; }
      if (l.trim()) html += `<p>${enLigne(l)}</p>`;
    }
    if (liste) html += '</ul>';
    return html;
  }

  function el(html) { const d = document.createElement('div'); d.innerHTML = html.trim(); return d.firstElementChild; }

  function sauverEtat() { C.ecrire('etat', etat); }

  function dialogue(message, oui, non) {
    return new Promise((resoudre) => {
      const fond = document.getElementById('dialogue');
      fond.innerHTML = `<div class="dialogue" role="dialog" aria-modal="true"><p>${enLigne(message)}</p>
        <div class="dialogue-boutons">${non ? `<button type="button" class="btn secondaire" data-r="0">${esc(non)}</button>` : ''}
        <button type="button" class="btn principal" data-r="1">${esc(oui)}</button></div></div>`;
      fond.hidden = false;
      const fin = (r) => { fond.hidden = true; fond.innerHTML = ''; resoudre(r); };
      fond.onclick = (e) => { const b = e.target.closest('button'); if (b) fin(b.dataset.r === '1'); else if (e.target === fond && non) fin(false); };
      fond.querySelector('[data-r="1"]').focus();
    });
  }

  /* ------------------------------------------------------------ état de Java */
  const pastille = document.getElementById('javaState');
  const barreJava = document.getElementById('progresJava');
  const bandeau = document.getElementById('bandeauJava');
  let minuteurPastille = null;

  function secondes() { return Math.round((performance.now() - Java.debutChargement) / 1000); }

  function majJava() {
    const e = Java.etat;
    const bloque = Java.bloque();
    pastille.className = 'java-state ' + e + (bloque ? ' bloque' : '');
    if (e === 'chargement') {
      const pc = Java.pourcentage();
      pastille.textContent = bloque ? 'Java bloqué ?' : `Java ${pc} %`;
      barreJava.hidden = false;
      barreJava.classList.toggle('bloque', bloque);
      barreJava.firstElementChild.style.width = pc + '%';
      barreJava.setAttribute('aria-valuenow', String(pc));
      if (bloque) {
        const immobile = Math.round((performance.now() - Java.progres.dernierMouvement) / 1000);
        bandeau.innerHTML = `<p><b>Le chargement de Java ne progresse plus depuis ${immobile} s.</b> ${Java.misEnPause ? 'Safari a mis la page en pause pendant que tu étais dans une autre app. ' : ''}Relance : ton code et ta progression sont sauvegardés.</p>
          <div class="actions"><button type="button" class="btn principal" data-relancer>Relancer Java</button><button type="button" class="btn secondaire" data-details>Détails</button></div>`;
        bandeau.hidden = false;
      } else {
        bandeau.hidden = true;
      }
    } else {
      barreJava.hidden = true;
      bandeau.hidden = e !== 'erreur';
      if (e === 'pret') pastille.textContent = 'Java prêt';
      else if (e === 'erreur') {
        pastille.textContent = 'Java indisponible';
        bandeau.innerHTML = `<p><b>Java n'a pas pu démarrer.</b> ${esc(Java.erreurInit || '')}</p><div class="actions"><button type="button" class="btn principal" data-relancer>Relancer Java</button></div>`;
      } else pastille.textContent = 'Java';
    }
    document.querySelectorAll('[data-attente-java]').forEach((x) => majBoutonAttente(x));
  }

  Java.surEtat((e) => {
    clearInterval(minuteurPastille);
    if (e === 'chargement') minuteurPastille = setInterval(majJava, 1000);
    majJava();
  });

  bandeau.addEventListener('click', (ev) => {
    if (ev.target.closest('[data-relancer]')) location.reload();
    else if (ev.target.closest('[data-details]')) detailsJava();
  });

  function detailsJava() {
    const p = Java.progres;
    const etape = Java.etape();
    const etapeTel = !p.telechargeFini
      ? `en cours : ${p.total ? Math.round(100 * p.fait / p.total) + ' %' : 'démarrage'}`
      : 'terminé ✓';
    const etapeComp = Java.etat === 'pret' ? 'terminé ✓'
      : (etape === 'compilateur' ? `en cours depuis ${Math.round((performance.now() - p.finTelechargement) / 1000)} s` : 'commence après le téléchargement');
    const immobile = Math.round((performance.now() - p.dernierMouvement) / 1000);
    const msg = Java.etat === 'pret'
      ? `Java 11 est prêt (préparé en ${Java.dureeChargement} s). La compilation et les tests se font dans ton téléphone, rien n'est envoyé sur internet.`
      : `**Étape 1 — Téléchargement de Java** (environ 15 Mo, puis gardé en cache) : ${etapeTel}.\n**Étape 2 — Préparation du compilateur** : ${etapeComp}.\nTemps écoulé : ${secondes()} s${Java.etat === 'chargement' ? ` ; dernier progrès il y a ${immobile} s` : ''}.\n\n**Comment savoir si c'est bloqué ?** Si le pourcentage ne bouge plus pendant 30 s, c'est bloqué : la pastille devient orange et un bouton « Relancer » apparaît. Pendant le chargement, garde Safari ouvert au premier plan (iOS met en pause les pages en arrière-plan).`;
    const enHTML = msg.split('\n').map((l) => l.trim() ? `<p>${enLigne(l)}</p>` : '').join('');
    const fond = document.getElementById('dialogue');
    fond.innerHTML = `<div class="dialogue" role="dialog" aria-modal="true">${enHTML}<p class="note">${esc(navigator.userAgent.replace(/^Mozilla\/5\.0 /, '').slice(0, 120))}</p>
      <div class="dialogue-boutons">${Java.etat !== 'pret' ? '<button type="button" class="btn secondaire" data-r="relancer">Relancer Java</button>' : ''}<button type="button" class="btn principal" data-r="ok">Fermer</button></div></div>`;
    fond.hidden = false;
    fond.onclick = (ev) => {
      const x = ev.target.closest('button');
      if (x && x.dataset.r === 'relancer') location.reload();
      else if (x || ev.target === fond) { fond.hidden = true; fond.innerHTML = ''; }
    };
  }

  pastille.addEventListener('click', detailsJava);

  function majBoutonAttente(b) {
    if (b.classList.contains('occupe')) return;
    b.querySelector('.sous') && (b.querySelector('.sous').textContent = Java.etat === 'chargement' ? `Java se prépare (${Java.pourcentage()} %), ton code partira dès qu'il est prêt` : '');
  }

  /* ------------------------------------------------------------ explications des erreurs de javac */
  const CLASSES_JAVA = ['String', 'System', 'Scanner', 'Integer', 'Double', 'Math', 'Object', 'Character', 'Boolean', 'Long', 'List', 'ArrayList', 'Map', 'HashMap', 'Set', 'HashSet', 'Arrays', 'Objects', 'StringBuilder'];
  const METHODES_COURANTES = ['length', 'size', 'toUpperCase', 'toLowerCase', 'trim', 'isEmpty', 'charAt', 'substring', 'indexOf', 'equals', 'toString'];

  function identifiants(fichiers) {
    const ids = new Set(CLASSES_JAVA);
    for (const f of fichiers) {
      const propre = (f.code || '').replace(/\/\*[\s\S]*?\*\//g, '').replace(/\/\/[^\n]*/g, '').replace(/"(?:[^"\\\n]|\\.)*"/g, '""');
      for (const m of propre.matchAll(/[A-Za-z_$][\w$]*/g)) ids.add(m[0]);
    }
    return ids;
  }

  function methodeDeclaree(fichiers, nom) {
    const re = new RegExp('\\b' + nom + '\\s*\\([^)]*\\)\\s*\\{');
    return fichiers.some((f) => re.test(f.code || '')) || METHODES_COURANTES.includes(nom);
  }

  /* Cas précis, fréquents chez un débutant avec les classes : messages ciblés. */
  function expliquerCible(e, fichiers) {
    const m = e.message;
    const sym = e.symbole || '';
    const nomSym = (sym.match(/^(?:variable|method|class) (\w+)/) || [])[1];
    if (/^cannot find symbol/.test(m) && nomSym) {
      const ids = identifiants(fichiers);
      const classes = new Set(CLASSES_JAVA);
      for (const f of fichiers) for (const x of (f.code || '').matchAll(/\bclass\s+([A-Za-z_$][\w$]*)/g)) classes.add(x[1]);
      // oubli de new : « Ticket(...) » appelé comme une méthode alors que Ticket est une classe
      const symMeth = sym.match(/^method (\w+)\(([^)]*)\)/);
      if (symMeth && classes.has(symMeth[1])) {
        return `Pour créer un objet, il faut le mot-clé \`new\` : \`new ${symMeth[1]}(${symMeth[2] ? '…' : ''})\`. Sans \`new\`, Java cherche une méthode qui s'appellerait ${symMeth[1]}.`;
      }
      // une majuscule de travers (getprix au lieu de getPrix, string au lieu de String)
      const proches = [...ids].filter((x) => x !== nomSym && x.toLowerCase() === nomSym.toLowerCase());
      const proche = proches.find((x) => classes.has(x) === /^class /.test(sym)) || proches[0];
      if (proche) return `Les majuscules comptent en Java : tu as écrit \`${nomSym}\`, le nom exact est \`${proche}\`.`;
      const symVar = sym.match(/^variable (\w+)/);
      if (symVar && symVar[1] === 'length' && /of type String/.test(e.lieu || '')) {
        return 'Pour une `String`, la longueur s\'écrit avec des parenthèses : `length()`. (Pour un tableau, c\'est `length` sans parenthèses.)';
      }
      if (symVar && symVar[1] === 'size') return 'Pour une liste, c\'est une méthode : `size()`, avec des parenthèses.';
      if (symVar && methodeDeclaree(fichiers, symVar[1])) {
        return `\`${symVar[1]}\` est une méthode : il manque les parenthèses, \`${symVar[1]}()\`.`;
      }
    }
    const ctor = m.match(/^constructor (\w+) in class (\w+) cannot be applied to given types/);
    if (ctor) {
      const avecVoid = fichiers.find((f) => new RegExp('\\bvoid\\s+' + ctor[1] + '\\s*\\(').test(f.code || ''));
      if (avecVoid) {
        return `Dans \`${avecVoid.nom}\`, \`void ${ctor[1]}(…)\` n'est pas un constructeur mais une méthode ordinaire : un constructeur n'a **pas de type de retour**. Enlève \`void\`.`;
      }
    }
    return null;
  }

  function expliquer(e, fichiers) {
    const cible = expliquerCible(e, fichiers || []);
    if (cible) return cible;
    const m = e.message;
    const sym = e.symbole || '';
    let r;
    const symVar = sym.match(/^variable (\w+)/);
    const symMeth = sym.match(/^method (\w+)\(([^)]*)\)/);
    const symClasse = sym.match(/^class (\w+)/);
    if (/^cannot find symbol/.test(m)) {
      if (symVar) r = `La variable \`${symVar[1]}\` n'existe pas ici : elle n'est pas encore créée, ou son nom est mal écrit (majuscules comprises).`;
      else if (symMeth) r = `La méthode \`${symMeth[1]}(${symMeth[2]})\` n'existe pas${e.lieu ? ' dans ' + traduireLieu(e.lieu) : ''} : elle manque, ou son nom ou ses paramètres ne correspondent pas.`;
      else if (symClasse) r = `La classe \`${symClasse[1]}\` est inconnue (nom mal écrit ? les noms de classe commencent par une majuscule : \`String\`, \`Scanner\`).`;
      else r = `Nom inconnu : \`${sym}\`.`;
    } else if (/^';' expected/.test(m)) r = 'Il manque un point-virgule `;` à la fin de l\'instruction (souvent sur la ligne indiquée ou celle d\'avant).';
    else if (/^'\)' expected/.test(m)) r = 'Il manque une parenthèse fermante `)`.';
    else if (/^'\(' expected/.test(m)) r = 'Il manque une parenthèse ouvrante `(`.';
    else if (/^'\{' expected/.test(m)) r = 'Il manque une accolade ouvrante `{`.';
    else if (/^'\}' expected|reached end of file while parsing/.test(m)) r = 'Il manque une accolade fermante `}` : chaque `{` doit avoir sa `}`.';
    else if (/^class, interface, enum,? or record expected|^class, interface, or enum expected/.test(m)) r = 'Du code se trouve en dehors de la classe : une accolade `}` en trop ferme la classe trop tôt.';
    else if (/^<identifier> expected/.test(m)) r = 'Java attend un nom à cet endroit : une instruction placée hors d\'une méthode, ou un mot mal placé ?';
    else if (/^illegal start of expression/.test(m)) r = 'Début d\'instruction impossible ici : vérifie les accolades (une méthode déclarée dans une autre ?) et les symboles de la ligne.';
    else if (/^illegal start of type/.test(m)) r = 'Instruction placée au mauvais endroit : le code exécutable va dans une méthode, pas directement dans la classe.';
    else if (/^not a statement/.test(m)) r = 'Ce n\'est pas une instruction complète (une valeur seule, ou `==` au lieu de `=` ?).';
    else if (/^missing return statement/.test(m)) r = 'Il manque un `return` : la méthode doit renvoyer une valeur dans tous les cas.';
    else if (/^unreachable statement/.test(m)) r = 'Cette ligne ne sera jamais exécutée (elle suit un `return`, un `break`…).';
    else if (/^variable (\w+) might not have been initialized/.test(m)) r = `La variable \`${m.match(/^variable (\w+)/)[1]}\` est utilisée sans avoir reçu de valeur.`;
    else if (/^variable (\w+) is already defined/.test(m)) r = `La variable \`${m.match(/^variable (\w+)/)[1]}\` est déclarée deux fois : enlève le type devant la seconde (\`x = …\` au lieu de \`int x = …\`).`;
    else if (/^incompatible types: (.+) cannot be converted to (.+)$/.test(m)) { const x = m.match(/^incompatible types: (.+) cannot be converted to (.+)$/); r = `Types incompatibles : une valeur de type \`${x[1]}\` ne peut pas aller là où Java attend un \`${x[2]}\`.`; }
    else if (/^incompatible types: possible lossy conversion from (\w+) to (\w+)/.test(m)) { const x = m.match(/from (\w+) to (\w+)/); r = `Conversion avec perte : un \`${x[1]}\` ne rentre pas dans un \`${x[2]}\` sans cast explicite.`; }
    else if (/^incompatible types: unexpected return value/.test(m)) r = 'Cette méthode est `void` : elle ne doit rien renvoyer (enlève la valeur après `return`, ou change le type de retour).';
    else if (/^incompatible types: missing return value/.test(m)) r = '`return` seul ne suffit pas : cette méthode doit renvoyer une valeur.';
    else if (/^(\w+) has private access in (\w+)/.test(m)) { const x = m.match(/^(\w+) has private access in (\w+)/); r = `\`${x[1]}\` est \`private\` dans \`${x[2]}\` : on ne peut pas y toucher depuis une autre classe (passe par un getter ou une méthode).`; }
    else if (/^non-static (variable|method) (\w+)/.test(m)) { const x = m.match(/^non-static (variable|method) (\w+)/); r = `\`${x[2]}\` appartient à un objet, mais on l'utilise depuis une méthode \`static\` (comme \`main\`) : crée d'abord un objet avec \`new\`, ou rends-le \`static\`.`; }
    else if (/^class (\w+) is public, should be declared in a file named/.test(m)) { const x = m.match(/^class (\w+)/); r = `La classe publique \`${x[1]}\` doit être dans un fichier \`${x[1]}.java\` : une seule classe \`public\` par fichier (enlève \`public\` devant les autres).`; }
    else if (/^constructor (\w+) in class (\w+) cannot be applied to given types/.test(m)) { const x = m.match(/^constructor (\w+)/); r = `Le constructeur de \`${x[1]}\` n'accepte pas ces paramètres (nombre ou types). ${detailTypes(e)}`; }
    else if (/^method (\w+) in class (\w+) cannot be applied to given types/.test(m)) { const x = m.match(/^method (\w+)/); r = `La méthode \`${x[1]}\` n'accepte pas ces paramètres (nombre ou types). ${detailTypes(e)}`; }
    else if (/^invalid method declaration; return type required/.test(m)) r = 'Méthode sans type de retour : ajoute `void`, `int`, `String`… Si c\'est un constructeur, son nom doit être exactement celui de la classe.';
    else if (/^bad operand types? for (binary|unary) operator '(.+)'/.test(m)) { const x = m.match(/operator '(.+)'/); r = `L'opérateur \`${x[1]}\` ne s'applique pas à ces types (par exemple \`&&\` entre deux nombres, ou \`>\` entre deux chaînes).`; }
    else if (/^unclosed string literal/.test(m)) r = 'Une chaîne n\'est pas fermée : il manque un guillemet `"`.';
    else if (/^unclosed character literal|^empty character literal/.test(m)) r = 'Un caractère s\'écrit entre apostrophes avec une seule lettre : `\'a\'`. Pour du texte, utilise des guillemets `"…"`.';
    else if (/^'else' without 'if'/.test(m)) r = '`else` sans `if` juste avant : vérifie les accolades et le `;` après la condition.';
    else if (/^cannot assign a value to final variable (\w+)/.test(m)) r = `\`${m.match(/variable (\w+)/)[1]}\` est \`final\` : sa valeur ne peut plus changer après la première affectation.`;
    else if (/^'var' is not allowed here/.test(m)) r = '`var` n\'est permis que pour une variable locale (dans une méthode), pas pour un attribut ni un paramètre.';
    else if (/^method does not override or implement a method from a supertype/.test(m)) r = '`@Override` : cette méthode ne redéfinit rien. Vérifie le nom et les paramètres exacts (par exemple `equals(Object autre)`, `toString()`).';
    else if (/^missing method body, or declare abstract/.test(m)) r = 'La méthode n\'a pas de corps : remplace le `;` après la parenthèse par `{ … }`.';
    else if (/^(\w+) is already defined in/.test(m)) r = 'Ce nom est déjà défini ici (méthode ou classe en double).';
    else if (/^incomparable types/.test(m)) r = 'Ces deux valeurs ne peuvent pas être comparées avec `==` (types sans rapport).';
    else if (/^array required, but/.test(m)) r = 'Les crochets `[ ]` ne s\'utilisent que sur un tableau.';
    else if (/^cannot return a value from method whose result type is void/.test(m)) r = 'Cette méthode est `void` : elle ne doit rien renvoyer.';
    else if (/^break outside switch or loop/.test(m)) r = '`break` ne s\'utilise que dans une boucle ou un `switch`.';
    else if (/^(int|double|long|boolean|char) cannot be dereferenced/.test(m)) r = `Un \`${m.split(' ')[0]}\` est un type primitif : il n'a pas de méthodes (pas de point après).`;
    else r = 'Le compilateur refuse cette ligne.';
    return r;
  }

  function detailTypes(e) {
    const req = e.suite.find((l) => /^\s*required:/.test(l));
    const fnd = e.suite.find((l) => /^\s*found:/.test(l));
    if (!req || !fnd) return '';
    const r = req.replace(/^\s*required:\s*/, '').replace('no arguments', 'aucun paramètre');
    const f = fnd.replace(/^\s*found:\s*/, '').replace('no arguments', 'aucun paramètre');
    return `Attendu : ${r} — donné : ${f}.`;
  }

  function traduireLieu(l) {
    const x = l.match(/^(?:class|variable \w+ of type) (\w+)/);
    return x ? `\`${x[1]}\`` : `\`${l}\``;
  }

  function blocErreurs(erreursBrutes, fichiers, surLigne) {
    const nomsEleve = fichiers.map((f) => f.nom);
    // dédoublonnage : une même erreur répétée (souvent dans les tests) n'apparaît qu'une fois
    const vues = new Set();
    const erreurs = [];
    for (const e of erreursBrutes) {
      const chezEleve = nomsEleve.includes(e.fichier);
      const cle = chezEleve ? `${e.fichier}|${e.ligne}|${e.message}|${e.symbole}` : `tests|${e.message}|${e.symbole}`;
      if (vues.has(cle)) continue;
      vues.add(cle);
      erreurs.push(e);
    }
    const box = el('<div class="resultats erreurs"></div>');
    const nb = erreurs.length;
    box.appendChild(el(`<h3 class="titre-res ko">✗ Ça ne compile pas (${nb} erreur${nb > 1 ? 's' : ''})</h3>`));
    const pourTests = erreurs.filter((e) => !nomsEleve.includes(e.fichier));
    // les erreurs dans ton code d'abord, puis celles vues par les tests
    erreurs.sort((a, b) => (nomsEleve.includes(b.fichier) ? 1 : 0) - (nomsEleve.includes(a.fichier) ? 1 : 0));
    const visibles = erreurs.slice(0, 5);
    for (const e of visibles) {
      const chezEleve = nomsEleve.includes(e.fichier);
      const carte = el(`<div class="carte-erreur">
        <div class="ou">${chezEleve ? `${esc(e.fichier)}, ligne ${e.ligne}` : 'Les tests utilisent quelque chose qui manque'}</div>
        <div class="pourquoi">${enLigne(expliquer(e, fichiers))}</div>
        ${chezEleve && e.codeLigne ? `<pre class="ligne-fautive">${esc(e.codeLigne.trim())}</pre>` : ''}
        <details class="brut"><summary>Message exact de javac</summary><pre>${esc(e.message + (e.symbole ? '\n  symbole : ' + e.symbole : '') + (e.lieu ? '\n  lieu : ' + e.lieu : ''))}</pre></details>
        ${chezEleve ? '<button type="button" class="btn lien">Aller à la ligne</button>' : ''}
      </div>`);
      if (chezEleve) carte.querySelector('button').addEventListener('click', () => surLigne(e.fichier, e.ligne));
      box.appendChild(carte);
    }
    if (nb > visibles.length) box.appendChild(el(`<p class="note">… et ${nb - visibles.length} autre(s). Corrige d'abord la première : les suivantes en découlent souvent.</p>`));
    else if (nb > 1) box.appendChild(el('<p class="note">Corrige d\'abord la première erreur : les suivantes en découlent souvent.</p>'));
    if (pourTests.length && pourTests.length === erreurs.length) {
      box.appendChild(el('<p class="note">Ton code compile, mais il ne contient pas encore tout ce que la consigne demande (un nom de méthode, de constructeur ou de classe exact). Relis la consigne : majuscules et paramètres comptent.</p>'));
    }
    return box;
  }

  /* ------------------------------------------------------------ navigation */
  function aller(cible) {
    if (location.hash !== '#' + cible) location.hash = cible;
    else rendre();
  }

  window.addEventListener('hashchange', rendre);

  document.getElementById('onglets').addEventListener('click', (e) => {
    const b = e.target.closest('button');
    if (!b) return;
    const v = b.dataset.vue;
    if (v === 'liste') aller('liste');
    else aller(v);
  });

  function marquerOnglet(v) {
    document.querySelectorAll('#onglets button').forEach((b) => b.classList.toggle('actif', b.dataset.vue === v));
  }

  let vueCourante = null;
  function cleDefilement() { return 'jm-liste-y' + (cours.prefixe ? ':' + cours.id : ''); }
  let rendus = 0;
  async function rendre() {
    if (!serie) return;   // pas encore chargé : demarrer() affichera la page
    const jeton = ++rendus;
    let h = decodeURIComponent(location.hash.replace(/^#/, '')) || 'liste';
    // « s5:ex12 » : exercice 12 de la série 5. Un lien sans préfixe (#ex12) est un lien de la série 4.
    let voulu = null;
    const m = h.match(/^([a-z0-9]+):(.+)$/);
    const cm = m && COURS.find((c) => c.hash && c.hash === m[1]);
    if (cm) { voulu = cm.id; h = m[2]; } else if (/^(ex\d+|notion-\w+)$/.test(h)) voulu = 'serie4';
    if (vueCourante === 'liste') { try { sessionStorage.setItem(cleDefilement(), String(window.scrollY)); } catch (e) { /* rien */ } }
    if (voulu && voulu !== cours.id) {
      try {
        await chargerCours(voulu);
        if (jeton !== rendus) return;   // l'adresse a encore changé pendant le chargement
      } catch (e) {
        if (jeton !== rendus) return;
        vue.innerHTML = '<section class="page"><p class="ko">Ce cours n\'a pas pu se charger : vérifie ta connexion, puis réessaie.</p><p><a class="btn principal" href="#cours">Choisir un cours</a></p></section>';
        return;
      }
    }
    vueCourante = (h === 'libre' || h === 'aide' || h === 'cours' || items.some((i) => i.id === h)) ? h : 'liste';
    BarreSymboles.el && (BarreSymboles.el.hidden = true);
    document.body.classList.remove('clavier');
    vue.innerHTML = '';
    window.scrollTo(0, 0);
    if (h === 'libre') { marquerOnglet('libre'); rendreLibre(); }
    else if (h === 'aide') { marquerOnglet('aide'); rendreAide(); }
    else if (h === 'cours') { marquerOnglet('liste'); rendreCours(); }
    else {
      marquerOnglet('liste');
      const it = items.find((i) => i.id === h);
      if (it) {
        C.ecrire('dernier', it.id);
        if (it.kind === 'notion') rendreNotion(it);
        else if (it.kind === 'etape') rendreEtape(it);
        else rendreExercice(it);
      } else rendreListe();
    }
  }

  /* ------------------------------------------------------------ liste */
  function rendreListe() {
    const exs = items.filter((i) => (i.kind === 'exercice' || i.kind === 'etape') && !i.java_requis);
    const faits = exs.filter((i) => etat[i.id] === 'reussi').length;
    const dernier = C.lire('dernier', null);
    const it = dernier && items.find((i) => i.id === dernier);
    const mot = cours.projet ? 'étapes réussies' : 'exercices réussis';
    let html = `<section class="page liste">
      <a class="changer-cours" href="#cours"><span class="cc-txt"><span class="cc-s">${esc(cours.court)}</span><span class="cc-t">${esc(cours.titre)}</span></span><span class="cc-b">Changer de cours ›</span></a>
      <div class="progres"><div class="progres-txt"><b>${faits}</b> / ${exs.length} ${mot}</div>
      <div class="jauge"><span style="width:${Math.round(100 * faits / exs.length)}%"></span></div></div>`;
    if (it) html += `<button type="button" class="btn principal reprendre" data-id="${it.id}">Reprendre : ${esc(libelle(it))}</button>`;
    else if (cours.projet && serie.intro) html += `<div class="bloc intro-projet">${md(serie.intro)}</div>`;
    const groupes = cours.projet ? serie.parties : serie.paliers;
    let noteP4 = false;
    for (const p of groupes) {
      html += `<h2 class="palier">${cours.projet ? 'Partie' : 'Palier'} ${p.num} — ${esc(p.titre)}</h2>`;
      if (!cours.projet && p.num === 5 && !noteP4 && !groupes.some((x) => x.num === 4)) {
        noteP4 = true;
        html += '<p class="palier-note">Il n\'y a pas de palier 4 dans cette série : après le niveau du cours vient directement le dépassement (notions hors cours).</p>';
      }
      if (p.intro) html += `<div class="intro">${md(p.intro)}</div>`;
      html += '<ul class="items">';
      for (const i of items.filter((x) => x.palier === p.id)) {
        const st = etat[i.id];
        const marque = i.kind === 'notion' ? (st === 'lu' ? '✓' : '📘') : (st === 'reussi' ? '✓' : st === 'essaye' ? '•' : String(i.num));
        const cls = i.kind === 'notion' ? 'notion' : 'exercice';
        let sous;
        if (i.kind === 'notion') sous = i.hors_cours ? 'Hors cours · à lire' : 'À lire, exemples à lancer';
        else if (i.kind === 'etape') sous = 'Étape ' + i.num + ' · ' + esc(i.fichiers_etape.join(', '));
        else sous = i.type === 'prediction' ? 'Prédire la sortie' : 'Exercice ' + i.num + (i.notions ? ' · ' + esc(i.notions) : '');
        if (i.java_requis) sous += ' · Java ' + i.java_requis + ' : à essayer dans VS Code';
        html += `<li><a href="#${lien(i.id)}" class="item ${cls} ${st || ''}"><span class="pastille-item">${marque}</span>
          <span class="txt"><span class="t">${esc(i.kind === 'notion' ? 'Notion ' + i.code_notion + ' · ' + i.titre : i.titre)}</span>
          <span class="s">${sous}</span></span></a></li>`;
      }
      html += '</ul>';
      if (p.apres) html += `<div class="intro apres-partie">${md(p.apres)}</div>`;
    }
    html += '</section>';
    vue.innerHTML = html;
    const r = vue.querySelector('.reprendre');
    if (r) r.addEventListener('click', () => aller(lien(r.dataset.id)));
    let y = 0;
    try { y = parseInt(sessionStorage.getItem(cleDefilement()) || '0', 10) || 0; } catch (e) { y = 0; }
    if (y) requestAnimationFrame(() => window.scrollTo(0, y));
  }

  function libelle(i) {
    if (i.kind === 'notion') return 'Notion ' + i.code_notion + ' · ' + i.titre;
    if (i.kind === 'etape') return 'Étape ' + i.num + ' · ' + i.titre;
    return 'Ex ' + i.num + ' · ' + i.titre;
  }

  function enTete(it) {
    const idx = items.indexOf(it);
    const prec = items[idx - 1], suiv = items[idx + 1];
    const p = (cours.projet ? serie.parties : serie.paliers).find((x) => x.id === it.palier);
    const h = el(`<div class="entete-item">
      <div class="nav-item">
        <a class="btn lien" href="#liste">‹ ${cours.projet ? 'Étapes' : 'Liste'}</a>
        <span class="fleches">
          <a class="btn rond ${prec ? '' : 'inactif'}" ${prec ? `href="#${lien(prec.id)}"` : ''} aria-label="Précédent">‹</a>
          <a class="btn rond ${suiv ? '' : 'inactif'}" ${suiv ? `href="#${lien(suiv.id)}"` : ''} aria-label="Suivant">›</a>
        </span>
      </div>
      <div class="sur-titre">${cours.projet ? 'Partie' : 'Palier'} ${p.num} — ${esc(p.titre)}${it.notions ? ' · ' + esc(it.notions) : ''}</div>
      <h1>${esc(libelle(it))}</h1></div>`);
    return h;
  }

  /* Du code qui demande un Java plus récent que celui de l'app (Java 11) : switch à flèches, blocs de texte. */
  function blocJavaRequis(it) {
    const raison = it.java_raison || 'Ce code';
    return el(`<div class="bloc note-etapes"><p><b>Java ${it.java_requis} et plus.</b> ${esc(raison)} : c'est arrivé avec Java ${it.java_requis}. Le Java de cette app est Java 11 : il ne peut pas compiler ce code, donc « Vérifier » et « Exécuter » ne marchent pas ici${it.kind === 'notion' ? ' pour cet exemple' : ''}.</p>
      <p>Lis ${it.kind === 'notion' ? 'la notion' : 'la consigne et la solution (bouton « Aide »)'}, puis essaie-le dans VS Code sur ton ordinateur${it.hors_cours ? ', ou passe à la suite : c\'est hors cours' : ''}.</p></div>`);
  }

  /* ------------------------------------------------------------ notion */
  function blocExemple(titre, fichiers, aide, lectureSeule) {
    const b = el(`<div class="exemple">${titre ? `<h4>${enLigne(titre)}</h4>` : ''}</div>`);
    if (fichiers.length > 1) {
      const onglets = el(`<div class="fichiers petits" role="tablist">${fichiers.map((f, i) => `<button type="button" role="tab" class="${i === 0 ? 'actif' : ''}" data-i="${i}">${esc(f.nom)}</button>`).join('')}</div>`);
      b.appendChild(onglets);
      const codes = fichiers.map((f, i) => el(`<pre class="code" ${i ? 'hidden' : ''}>${esc(f.code)}</pre>`));
      codes.forEach((c) => b.appendChild(c));
      onglets.addEventListener('click', (e) => {
        const x = e.target.closest('button');
        if (!x) return;
        onglets.querySelectorAll('button').forEach((y) => y.classList.toggle('actif', y === x));
        codes.forEach((c, i) => { c.hidden = i !== +x.dataset.i; });
      });
    } else {
      b.appendChild(el(`<pre class="code">${esc(fichiers[0].code)}</pre>`));
    }
    if (lectureSeule) {   // demande un Java plus récent que celui de l'app : à lire seulement
      b.appendChild(el('<p class="note">À lire : le Java de cette app (Java 11) ne peut pas exécuter ce code.</p>'));
      return b;
    }
    const actions = el(`<div class="actions"><button type="button" class="btn principal" data-attente-java>${aide ? esc(aide) : 'Exécuter'}<span class="sous"></span></button>
      <button type="button" class="btn secondaire">Le modifier dans Code libre</button></div>`);
    b.appendChild(actions);
    const zone = el('<div class="sortie-zone"></div>');
    b.appendChild(zone);
    const [bExec, bLibre] = actions.querySelectorAll('button');
    bExec.addEventListener('click', () => executerFichiers(bExec, zone, fichiers));
    bLibre.addEventListener('click', () => versLibre(fichiers));
    return b;
  }

  async function versLibre(fichiers) {
    const lib = lireLibre();
    const actuel = lib.fichiers.map((f) => f.code).join('\n');
    const nouveau = fichiers.map((f) => f.code).join('\n');
    if (actuel.trim() && actuel !== nouveau && !lib.fichiers.every((f) => MODELES.some((m) => m.fichiers.some((x) => x === f.code)))) {
      if (!(await dialogue('Remplacer le programme actuel de « Code libre » par cet exemple ?', 'Remplacer', 'Annuler'))) return;
    }
    ecrireLibre({ fichiers: fichiers.map((f) => ({ code: f.code })), entree: '', actif: 0 });
    aller('libre');
  }

  function rendreNotion(no) {
    if (etat[no.id] !== 'lu') { etat[no.id] = 'lu'; sauverEtat(); }
    const page = el('<section class="page notion-page"></section>');
    page.appendChild(enTete(no));
    if (no.java_requis) page.appendChild(blocJavaRequis(no));
    if (no.en_bref) page.appendChild(el(`<div class="bloc en-bref"><h3>En bref</h3><p>${enLigne(no.en_bref)}</p></div>`));
    page.appendChild(el(`<details class="bloc" ${no.en_bref ? '' : 'open'}><summary>${no.en_bref ? 'L\'explication complète' : 'L\'explication'}</summary>${md(no.idee)}</details>`));
    if (no.syntaxe) page.appendChild(el(`<div class="bloc"><h3>Syntaxe</h3><pre class="code">${esc(no.syntaxe)}</pre></div>`));
    const exemples = [{ titre: 'L\'exemple du cours', fichiers: [{ nom: Java.nomFichier(no.exemple), code: no.exemple }], lecture: !!no.java_requis }]
      .concat(no.exemple_java11 ? [{ titre: 'Le même programme sans bloc de texte, pour l\'exécuter ici (Java 11)', fichiers: [{ nom: Java.nomFichier(no.exemple_java11), code: no.exemple_java11 }] }] : [])
      .concat(no.exemples_plus || []);
    const bx = el(`<div class="bloc exemples-notion"><h3>Exemples (${exemples.length})</h3><p class="note">Lis chaque exemple, devine ce qu'il affiche, puis exécute-le.</p></div>`);
    exemples.forEach((x, i) => bx.appendChild(blocExemple(`${i + 1}. ${x.titre}`, x.fichiers, null, x.lecture)));
    page.appendChild(bx);
    if (no.complement) page.appendChild(el(`<div class="bloc complement">${md(no.complement)}</div>`));
    if (no.retenir) page.appendChild(el(`<div class="bloc"><h3>À retenir</h3>${md(no.retenir)}</div>`));
    if (no.piege) {
      const pg = el(`<div class="bloc piege"><h3>Piège</h3>${md(no.piege.charAt(0).toUpperCase() + no.piege.slice(1))}</div>`);
      if (no.piege_code) pg.appendChild(blocExemple('', [{ nom: Java.nomFichier(no.piege_code), code: no.piege_code }], 'Essayer le piège', !!no.java_requis));
      page.appendChild(pg);
    }
    page.appendChild(navBas(no));
    vue.appendChild(page);
  }

  function navBas(it) {
    const idx = items.indexOf(it);
    const suiv = items[idx + 1];
    return el(`<div class="nav-bas">${suiv ? `<a class="btn principal" href="#${lien(suiv.id)}">Suivant : ${esc(libelle(suiv))} ›</a>` : '<a class="btn principal" href="#liste">Retour à la liste</a>'}</div>`);
  }

  /* Trouve la classe à lancer parmi plusieurs fichiers : celle qui contient main. */
  function principale(fichiers) {
    const avecMain = fichiers.find((f) => /static\s+void\s+main\s*\(/.test(f.code.replace(/\/\/[^\n]*/g, '')));
    return Java.classePrincipale((avecMain || fichiers[0]).code);
  }

  async function executerFichiers(bouton, zone, fichiers, entree) {
    const fs = fichiers.map((f) => ({ nom: f.nom || Java.nomFichier(f.code), code: f.code }));
    occuper(bouton, true);
    zone.innerHTML = '';
    try {
      const r = await Java.executer(fs, principale(fs), entree || '');
      zone.appendChild(rendreExecution(r, fs, null));
    } catch (e) {
      zone.appendChild(el(`<div class="resultats"><p class="ko">Java n'a pas pu s'exécuter : ${esc(e.message || e)}</p></div>`));
    } finally {
      occuper(bouton, false);
    }
  }

  function rendreExecution(r, fichiers, surLigne) {
    if (r.etape === 'compilation') return blocErreurs(r.erreurs, fichiers, surLigne || (() => {}));
    const box = el('<div class="resultats execution"></div>');
    if (r.erreur) box.appendChild(el(`<p class="ko exception">⚠ ${esc(r.erreur)}</p>`));
    box.appendChild(el(`<div class="titre-sortie">Sortie <span class="duree">${(r.ms / 1000).toFixed(1)} s</span></div>`));
    box.appendChild(el(`<pre class="sortie">${r.sortie ? esc(r.sortie) : '<span class="vide">(rien n\'a été affiché)</span>'}</pre>`));
    return box;
  }

  function occuper(b, oui) {
    if (!b.dataset.texte) b.dataset.texte = b.firstChild.textContent;
    b.classList.toggle('occupe', oui);
    b.disabled = oui;
    b.firstChild.textContent = oui ? (Java.etat === 'pret' ? 'Java travaille…' : 'Java se prépare…') : b.dataset.texte;
    const s = b.querySelector('.sous');
    if (s) s.textContent = '';
    if (!oui) majBoutonAttente(b);
  }

  /* ------------------------------------------------------------ exercice */
  function codeSauve(ex) { return C.lire('code:' + ex.id, null); }

  function fichiersCourants(ex) {
    const sauve = codeSauve(ex) || {};
    return ex.fichiers.map((f) => ({ nom: f.nom, code: f.modifiable && sauve[f.nom] != null ? sauve[f.nom] : f.code, modifiable: f.modifiable }));
  }

  function rendreExercice(ex) {
    if (ex.type === 'prediction') return rendrePrediction(ex);
    const page = el('<section class="page exercice-page"></section>');
    page.appendChild(enTete(ex));
    const consigne = el(`<div class="bloc consigne">${md(ex.consigne)}</div>`);
    if (ex.exemples && ex.exemples.length) {
      consigne.appendChild(el(`<div class="exemples"><h3>Exemples</h3><ul>${ex.exemples.map((x) => `<li><code>${esc(x.appel)}</code> → <code>${esc(x.resultat)}</code></li>`).join('')}</ul></div>`));
    }
    page.appendChild(consigne);
    if (ex.java_requis) page.appendChild(blocJavaRequis(ex));
    if (ex.exactitude) page.appendChild(el(`<div class="bloc precision"><h3>Précision</h3>${md(ex.exactitude)}</div>`));
    if (ex.rappel) page.appendChild(el(`<details class="bloc rappel"><summary>Rappel</summary>${md(ex.rappel)}</details>`));
    page.appendChild(el(`<details class="bloc tests-prevus"><summary>Ce que vérifient les tests (${ex.tests_noms.length})</summary><ul>${ex.tests_noms.map((n) => `<li>${esc(n)}</li>`).join('')}</ul>${ex.montre && ex.montre.length ? `<p class="note">${ex.montre.map(enLigne).join('<br>')}</p>` : ''}</details>`));

    const fichiers = fichiersCourants(ex);
    const onglets = el(`<div class="fichiers" role="tablist">${fichiers.map((f, i) => `<button type="button" role="tab" class="${i === 0 ? 'actif' : ''}" data-i="${i}">${esc(f.nom)} ${f.modifiable ? '' : '<span class="cadenas" title="lecture seule">🔒</span>'}</button>`).join('')}</div>`);
    page.appendChild(onglets);
    page.appendChild(barreEditeur());
    const zoneEd = el('<div class="zone-editeurs"></div>');
    page.appendChild(zoneEd);
    const editeurs = fichiers.map((f, i) => {
      const box = el(`<div class="panneau" ${i === 0 ? '' : 'hidden'}></div>`);
      if (!f.modifiable) box.appendChild(el(`<p class="note">${/^App/.test(f.nom.split('/').pop()) ? 'Fichier en lecture seule : il montre comment ta classe est utilisée.' : 'Classe fournie, en lecture seule : tu t\'en sers sans la modifier.'} Ton travail est dans ${fichiers.filter((x) => x.modifiable).length > 1 ? 'les onglets' : 'l\'onglet'} sans 🔒.</p>`));
      zoneEd.appendChild(box);
      const ed = new Editeur(box, {
        valeur: f.code, lectureSeule: !f.modifiable, etiquette: f.nom,
        surChangement: () => {
          clearTimeout(minuteurSauvegarde);
          minuteurSauvegarde = setTimeout(() => sauverCode(ex, fichiers, editeurs), 250);
        },
      });
      return ed;
    });
    function montrerOnglet(i) {
      onglets.querySelectorAll('button').forEach((b, j) => b.classList.toggle('actif', j === i));
      zoneEd.querySelectorAll('.panneau').forEach((p, j) => { p.hidden = j !== i; });
    }
    onglets.addEventListener('click', (e) => { const b = e.target.closest('button'); if (b) montrerOnglet(+b.dataset.i); });

    const actions = el(`<div class="actions barre-actions">
      <button type="button" class="btn principal grand" data-attente-java>Vérifier<span class="sous"></span></button>
      <button type="button" class="btn secondaire" data-a="aide">Aide</button>
      <button type="button" class="btn secondaire" data-a="reinit" aria-label="Réinitialiser l'exercice">↺</button></div>`);
    page.appendChild(actions);
    const zoneAide = el('<div class="zone-aide"></div>');
    page.appendChild(zoneAide);
    const zoneRes = el('<div class="zone-resultats" aria-live="polite"></div>');
    page.appendChild(zoneRes);
    if (ex.plus_loin) page.appendChild(el(`<details class="bloc"><summary>Pour aller plus loin</summary>${md(ex.plus_loin)}</details>`));
    page.appendChild(navBas(ex));
    vue.appendChild(page);
    majBoutonAttente(actions.querySelector('[data-attente-java]'));

    const surLigne = (nom, ligne) => {
      const i = fichiers.findIndex((f) => f.nom === nom);
      if (i < 0) return;
      montrerOnglet(i);
      editeurs[i].marquer([ligne]);
      editeurs[i].allerLigne(ligne);
    };

    const bVerif = actions.querySelector('[data-attente-java]');
    bVerif.addEventListener('click', async () => {
      sauverCode(ex, fichiers, editeurs);
      const fs = fichiers.map((f, i) => ({ nom: f.nom, code: editeurs[i].valeur }));
      zoneRes.innerHTML = '';
      if (ex.java_requis) { zoneRes.appendChild(blocJavaRequis(ex)); return; }
      const intact = ex.fichiers.every((f, i) => !f.modifiable || editeurs[i].valeur.trim() === f.code.trim());
      if (intact && !ex.a_corriger) {
        const cible = ex.fichiers.find((f) => f.modifiable && f.code.includes('Votre code ici')) || ex.fichiers.find((f) => f.modifiable);
        zoneRes.appendChild(el(`<div class="resultats"><h3 class="titre-res">Tu n'as encore rien écrit</h3>
          <p>Complète ${cible ? `<code>${esc(cible.nom)}</code>` : 'le code'}${cible && cible.code.includes('Votre code ici') ? ' entre « Votre code ici » et « Fin de votre code »' : ''}, en suivant la consigne, puis appuie à nouveau sur « Vérifier ». Bloqué ? Le bouton « Aide » donne un indice.</p></div>`));
        return;
      }
      occuper(bVerif, true);
      try {
        const r = await Java.verifier(fs, ex.tests_java);
        afficherVerification(ex, r, zoneRes, fichiers.map((f) => f.nom), surLigne, editeurs, fichiers);
      } catch (e) {
        zoneRes.appendChild(el(`<div class="resultats"><p class="ko">Java n'a pas pu s'exécuter : ${esc(e.message || e)}. Recharge la page si cela continue.</p></div>`));
      } finally {
        occuper(bVerif, false);
        zoneRes.scrollIntoView({ behavior: 'smooth', block: 'start' });
      }
    });
    actions.querySelector('[data-a="aide"]').addEventListener('click', () => aideSuivante(ex, zoneAide, editeurs, fichiers));
    actions.querySelector('[data-a="reinit"]').addEventListener('click', async () => {
      if (!(await dialogue('Remettre cet exercice à zéro ? Ton code actuel sera effacé.', 'Remettre à zéro', 'Annuler'))) return;
      C.effacer('code:' + ex.id);
      C.effacer('aide:' + ex.id);
      rendre();
    });
    const niveau = C.lire('aide:' + ex.id, 0);
    for (let n = 1; n <= niveau; n++) montrerAide(ex, zoneAide, n, editeurs, fichiers, false);
  }

  function sauverCode(ex, fichiers, editeurs) {
    const o = {};
    fichiers.forEach((f, i) => { if (f.modifiable) o[f.nom] = editeurs[i].valeur; });
    C.ecrire('code:' + ex.id, o);
    if (!etat[ex.id]) { etat[ex.id] = 'essaye'; sauverEtat(); }
  }

  function afficherVerification(ex, r, zone, noms, surLigne, editeurs, fichiers) {
    if (r.etape === 'compilation') {
      zone.appendChild(blocErreurs(r.erreurs, fichiers.map((f, i) => ({ nom: f.nom, code: editeurs[i].valeur })), surLigne));
      const lignesParFichier = {};
      for (const e of r.erreurs) (lignesParFichier[e.fichier] = lignesParFichier[e.fichier] || []).push(e.ligne);
      fichiers.forEach((f, i) => editeurs[i].marquer(lignesParFichier[f.nom] || []));
      if (etat[ex.id] !== 'reussi') { etat[ex.id] = 'essaye'; sauverEtat(); }
      return;
    }
    const ok = r.tests.filter((t) => t.statut === 'OK').length;
    const total = r.tests.length;
    const reussi = total > 0 && ok === total;
    const box = el(`<div class="resultats tests ${reussi ? 'gagne' : ''}"></div>`);
    if (reussi) {
      box.appendChild(el(`<h3 class="titre-res ok">✓ Bravo, ${ex.kind === 'etape' ? 'étape réussie' : 'exercice réussi'} : ${ok}/${total} tests</h3>`));
      etat[ex.id] = 'reussi';
    } else {
      box.appendChild(el(`<h3 class="titre-res ko">${ok}/${total} tests réussis</h3>`));
      if (etat[ex.id] !== 'reussi') etat[ex.id] = 'essaye';
    }
    sauverEtat();
    const ul = el('<ul class="liste-tests"></ul>');
    for (const t of r.tests) {
      ul.appendChild(el(`<li class="${t.statut === 'OK' ? 'ok' : 'ko'}"><span class="ic">${t.statut === 'OK' ? '✓' : '✗'}</span><span><b>${esc(t.nom)}</b>${t.statut === 'OK' ? '' : `<span class="msg">${esc(t.message)}</span>`}</span></li>`));
    }
    box.appendChild(ul);
    if (total === 0) box.appendChild(el('<p class="ko">Aucun test n\'a pu tourner. Recharge la page si cela recommence.</p>'));
    if (r.affiche && r.affiche.trim()) box.appendChild(el(`<details class="affiche"><summary>Ce que ton code a affiché</summary><pre class="sortie">${esc(r.affiche)}</pre></details>`));
    box.appendChild(el(`<p class="duree-txt">Compilé et testé en ${(r.ms / 1000).toFixed(1)} s</p>`));
    if (reussi) {
      const idx = items.indexOf(ex);
      const suiv = items[idx + 1];
      if (suiv) box.appendChild(el(`<a class="btn principal" href="#${lien(suiv.id)}">Continuer : ${esc(libelle(suiv))} ›</a>`));
    }
    zone.appendChild(box);
  }

  const AIDES = ['Indice', 'Décomposition', 'Erreur fréquente', 'Solution'];

  async function aideSuivante(ex, zone, editeurs, fichiers) {
    const niveau = C.lire('aide:' + ex.id, 0);
    if (niveau >= 4) { zone.lastElementChild && zone.lastElementChild.scrollIntoView({ behavior: 'smooth' }); return; }
    if (niveau === 3) {
      if (!(await dialogue('Voir la solution ? Essaie d\'abord avec l\'indice et la décomposition : tu retiens mieux ce que tu trouves toi-même.', 'Voir la solution', 'Je continue'))) return;
    }
    C.ecrire('aide:' + ex.id, niveau + 1);
    montrerAide(ex, zone, niveau + 1, editeurs, fichiers, true);
  }

  function montrerAide(ex, zone, n, editeurs, fichiers, defiler) {
    let corps = '';
    if (n === 1) corps = md(ex.indice);
    else if (n === 2) corps = md(ex.decomposition);
    else if (n === 3) corps = md(ex.erreur);
    else if (n === 4) {
      if (ex.type === 'prediction') corps = `<pre class="code">${esc(ex.solution_commentee)}</pre>`;
      else corps = ex.solution.filter((f, i) => ex.fichiers[i].modifiable).map((f) => `<div class="sol"><div class="sol-nom">${esc(f.nom)}</div><pre class="code">${esc(f.code)}</pre></div>`).join('') +
        '<button type="button" class="btn secondaire" data-copier>Copier la solution dans l\'éditeur</button>';
    }
    const b = el(`<div class="bloc aide aide-${n}"><h3>${AIDES[n - 1]}</h3>${corps}${n < 4 ? `<p class="note">Encore bloqué ? Appuie à nouveau sur « Aide » pour : ${AIDES[n].toLowerCase()}.</p>` : ''}</div>`);
    const copier = b.querySelector('[data-copier]');
    if (copier) copier.addEventListener('click', async () => {
      if (!(await dialogue('Remplacer ton code par la solution ?', 'Remplacer', 'Annuler'))) return;
      ex.solution.forEach((f, i) => { if (ex.fichiers[i].modifiable) editeurs[i].valeur = f.code; });
      sauverCode(ex, fichiers, editeurs);
    });
    zone.appendChild(b);
    if (defiler) b.scrollIntoView({ behavior: 'smooth', block: 'start' });
  }

  /* ------------------------------------------------------------ choix du cours */
  let demandeCours = 0;
  /* Charge un cours. Si une autre demande arrive pendant le téléchargement, c'est la dernière qui gagne
     (renvoie false pour les demandes dépassées). */
  async function chargerCours(id) {
    const n = ++demandeCours;
    const c = COURS.find((x) => x.id === id) || COURS.find((x) => x.id === 'serie4');
    if (!donnees[c.id]) {
      const r = await fetch(c.fichier, { cache: 'no-cache' });
      if (!r.ok) throw new Error('cours introuvable');
      donnees[c.id] = await r.json();
    }
    if (n !== demandeCours) return false;
    cours = c;
    serie = donnees[c.id];
    items = serie.items;
    etat = C.lire('etat', {});
    S.ecrire('cours', c.id);
    const marque = document.getElementById('marqueCours');
    if (marque) marque.textContent = '· ' + c.court;
    document.title = 'Java mobile · ' + c.court;
    const onglet = document.querySelector('#onglets [data-vue="liste"]');
    if (onglet) onglet.lastChild.textContent = c.projet ? 'Étapes' : 'Exercices';
    window.__jm = { serie, items, S, C, Java, cours, chargerCours };
    return true;
  }

  function reussisDans(c) {
    const e = S.lire(c.prefixe + 'etat', {});
    return Object.keys(e).filter((k) => e[k] === 'reussi').length;
  }

  function rendreCours() {
    const carte = (c) => {
      const n = reussisDans(c);
      const actif = c.id === cours.id;
      const debut = !n && !Object.keys(S.lire(c.prefixe + 'etat', {})).length;
      return `<li><button type="button" class="item cours-item ${actif ? 'actif' : ''} ${n >= c.total ? 'reussi' : ''}" data-c="${c.id}">
        <span class="pastille-item">${c.projet ? '🎬' : c.court.replace('Série ', '')}</span>
        <span class="txt"><span class="t">${esc(c.titre)}</span>
        ${c.desc ? `<span class="s desc">${esc(c.desc)}</span>` : ''}
        <span class="s">${esc(c.court)} · ${debut ? 'pas commencé' : n + ' / ' + c.total + (c.projet ? ' étapes' : ' exercices')}${actif ? ' · <b>ouvert</b>' : ''}</span>
        <span class="jauge mini"><span style="width:${Math.round(100 * n / c.total)}%"></span></span></span></button></li>`;
    };
    const page = el(`<section class="page cours-page">
      <h1>Choisis ton cours</h1>
      <p class="note">Chaque cours garde son code et sa progression : tu peux passer de l'un à l'autre quand tu veux.</p>
      <h2 class="palier">Séries d'exercices</h2>
      <ul class="items">${COURS.filter((c) => !c.projet).map(carte).join('')}</ul>
      <h2 class="palier">Projet guidé</h2>
      <ul class="items">${COURS.filter((c) => c.projet).map(carte).join('')}</ul>
    </section>`);
    page.addEventListener('click', async (e) => {
      const b = e.target.closest('[data-c]');
      if (!b) return;
      b.disabled = true;
      try {
        if (!(await chargerCours(b.dataset.c))) return;
        aller('liste');
      } catch (err) {
        b.disabled = false;
        dialogue('Impossible de charger ce cours : vérifie ta connexion, puis réessaie.', 'OK');
      }
    });
    vue.appendChild(page);
  }

  /* ------------------------------------------------------------ projet guidé (le cinéma) */
  /* Les fichiers du projet sont communs à toutes les étapes : jm1:cinema/f:<chemin>. */
  function fichiersProjet() {
    return serie.fichiers.map((f) => ({ nom: f.nom, code: f.modifiable ? C.lire('f:' + f.nom, f.code) : f.code, modifiable: f.modifiable }));
  }

  /* Un fichier tel qu'il serait au début de l'étape n, les étapes d'avant faites avec le corrigé. */
  function fichierAuDebut(nom, n) {
    let code = serie.fichiers.find((f) => f.nom === nom).code;
    for (const it of items) {
      if (it.num >= n) break;
      for (const m of it.morceaux) if (m.nom === nom && code.split(m.avant).length === 2) code = code.replace(m.avant, () => m.apres);
    }
    return code;
  }

  /* L'endroit d'un TODO est intact si on y retrouve, à l'identique, la ligne d'avant, le TODO et les deux lignes
     d'après, comme au début de l'étape : du code écrit sous le TODO (en le gardant) compte comme du travail. */
  function contexteTodo(m, n) {
    const ref = fichierAuDebut(m.nom, n);
    const i = ref.indexOf(m.avant);
    if (i < 0) return m.avant;
    const debut = ref.lastIndexOf('\n', Math.max(0, i - 2)) + 1;
    let fin = i + m.avant.length;
    for (let k = 0; k < 2 && fin < ref.length; k++) { const j = ref.indexOf('\n', fin); fin = j < 0 ? ref.length : j + 1; }
    return ref.slice(debut, fin);
  }
  function morceauIntact(code, m, n) {
    return code.split(contexteTodo(m, n)).length === 2 && code.split(m.avant).length === 2;
  }

  /* Remplit avec le corrigé les endroits encore intacts. Renvoie le nombre d'endroits remplis. */
  function remplirAvecCorrige(etapes, editeurs, fichiers) {
    let n = 0;
    for (const it of etapes) {
      for (const m of it.morceaux) {
        const i = fichiers.findIndex((f) => f.nom === m.nom);
        if (i < 0) continue;
        const v = editeurs[i].valeur;
        if (morceauIntact(v, m, it.num)) { editeurs[i].valeur = v.replace(m.avant, () => m.apres); n++; }
      }
    }
    return n;
  }

  function etapeIntacte(it, editeurs, fichiers) {
    return it.morceaux.every((m) => {
      const i = fichiers.findIndex((f) => f.nom === m.nom);
      return i >= 0 && morceauIntact(editeurs[i].valeur, m, it.num);
    });
  }

  function rendreEtape(it) {
    const page = el('<section class="page exercice-page etape-page"></section>');
    page.appendChild(enTete(it));
    page.appendChild(el(`<div class="bloc consigne">
      <div class="sujet">${md(it.sujet)}</div>
      <h3>En clair</h3>${md(it.clair)}
      <p><b>Où :</b> ${enLigne(it.ou)}. <button type="button" class="btn lien" data-a="todo">Aller au TODO ›</button></p>
      <p><b>Modèle :</b> ${enLigne(it.modele)}</p>
      ${it.modele_code ? `<div class="sol"><div class="sol-nom">service/ListeDAttente.java (le modèle)</div><pre class="code">${esc(it.modele_code)}</pre></div>` : ''}
      ${it.pour_verifier ? `<p><b>Pour vérifier :</b> ${enLigne(it.pour_verifier)}</p>` : ''}</div>`));
    page.appendChild(el(`<details class="bloc tests-prevus"><summary>Ce que vérifient les tests (${it.tests_noms.length})</summary><ul>${it.tests_noms.map((n) => `<li>${esc(n)}</li>`).join('')}</ul></details>`));

    const fichiers = fichiersProjet();
    const premier = Math.max(0, fichiers.findIndex((f) => f.nom === it.fichiers_etape[0]));
    const onglets = el(`<div class="fichiers" role="tablist">${fichiers.map((f, i) => `<button type="button" role="tab" class="${i === premier ? 'actif' : ''} ${it.fichiers_etape.includes(f.nom) ? 'a-faire' : ''}" data-i="${i}">${esc(f.nom)}${it.fichiers_etape.includes(f.nom) ? ' ✎' : ''}${f.modifiable ? '' : ' <span class="cadenas" title="lecture seule">🔒</span>'}</button>`).join('')}</div>`);
    const avant = items.filter((x) => x.num < it.num && etat[x.id] !== 'reussi');
    const noteAvant = avant.length ? el(`<div class="bloc note-etapes"><p>${avant.length === 1 ? `L'étape ${avant[0].num} n'est pas encore validée` : `Les étapes ${avant.map((x) => x.num).join(', ')} ne sont pas encore validées`} : les tests de cette étape peuvent en avoir besoin.</p>
      <button type="button" class="btn secondaire">Remplir ${avant.length === 1 ? 'cette étape' : 'ces étapes'} avec le corrigé</button>
      <p class="note">Seuls les endroits encore vides (le TODO intact) sont remplis : ce que tu as écrit ne change pas.</p></div>`) : null;
    if (noteAvant) page.appendChild(noteAvant);
    page.appendChild(onglets);
    page.appendChild(barreEditeur());
    const zoneEd = el('<div class="zone-editeurs"></div>');
    page.appendChild(zoneEd);
    let minuteur = null;
    const sauver = () => {
      fichiers.forEach((f, i) => { if (f.modifiable) C.ecrire('f:' + f.nom, editeurs[i].valeur); });
      if (!etat[it.id]) { etat[it.id] = 'essaye'; sauverEtat(); }
    };
    const editeurs = fichiers.map((f, i) => {
      const box = el(`<div class="panneau" ${i === premier ? '' : 'hidden'}></div>`);
      if (!f.modifiable) box.appendChild(el('<p class="note">Le modèle, déjà écrit (lecture seule) : inspire-toi de sa forme.</p>'));
      zoneEd.appendChild(box);
      return new Editeur(box, {
        valeur: f.code, lectureSeule: !f.modifiable, etiquette: f.nom,
        surChangement: () => { clearTimeout(minuteur); minuteur = setTimeout(sauver, 250); },
      });
    });
    function montrerOnglet(i) {
      onglets.querySelectorAll('button').forEach((b, j) => b.classList.toggle('actif', j === i));
      zoneEd.querySelectorAll('.panneau').forEach((p, j) => { p.hidden = j !== i; });
      Editeur.reajuster && Editeur.reajuster();
    }
    onglets.addEventListener('click', (e) => { const b = e.target.closest('button'); if (b) montrerOnglet(+b.dataset.i); });
    // l'onglet de l'étape est visible (les 7 onglets ne tiennent pas sur l'écran)
    requestAnimationFrame(() => {
      const b = onglets.querySelectorAll('button')[premier];
      if (b) onglets.scrollLeft = Math.max(0, b.offsetLeft - 12);
    });
    page.querySelector('[data-a="todo"]').addEventListener('click', () => {
      for (const nom of it.fichiers_etape) {
        const i = fichiers.findIndex((f) => f.nom === nom);
        const k = i < 0 ? -1 : editeurs[i].valeur.split('\n').findIndex((l) => l.includes('TODO étape ' + it.num + ' '));
        if (k >= 0) {
          montrerOnglet(i);
          onglets.querySelectorAll('button')[i].scrollIntoView({ inline: 'center', block: 'nearest' });
          editeurs[i].allerLigne(k + 1);
          return;
        }
      }
      montrerOnglet(premier);
      dialogue('Le commentaire « TODO étape ' + it.num + ' » n\'est plus dans le fichier : tu as déjà écrit à cet endroit.', 'OK');
    });

    const actions = el(`<div class="actions barre-actions">
      <button type="button" class="btn principal grand" data-attente-java>Vérifier<span class="sous"></span></button>
      <button type="button" class="btn secondaire" data-a="app">Lancer App</button>
      <button type="button" class="btn secondaire" data-a="aide">Aide</button>
      <button type="button" class="btn secondaire" data-a="reinit" aria-label="Remettre les fichiers de l'étape au début">↺</button></div>`);
    page.appendChild(actions);
    const zoneAide = el('<div class="zone-aide"></div>');
    page.appendChild(zoneAide);
    const zoneRes = el('<div class="zone-resultats" aria-live="polite"></div>');
    page.appendChild(zoneRes);
    page.appendChild(navBas(it));
    vue.appendChild(page);
    majBoutonAttente(actions.querySelector('[data-attente-java]'));

    const surLigne = (nom, ligne) => {
      const i = fichiers.findIndex((f) => f.nom === nom);
      if (i < 0) return;
      montrerOnglet(i);
      editeurs[i].marquer([ligne]);
      editeurs[i].allerLigne(ligne);
    };
    const courants = () => fichiers.map((f, i) => ({ nom: f.nom, code: editeurs[i].valeur }));

    if (noteAvant) noteAvant.querySelector('button').addEventListener('click', () => {
      const n = remplirAvecCorrige(avant, editeurs, fichiers);
      sauver();
      noteAvant.innerHTML = `<p>${n ? `C'est fait : ${n} endroit${n > 1 ? 's' : ''} rempli${n > 1 ? 's' : ''} avec le corrigé.` : 'Rien à remplir : tu avais déjà écrit à chaque endroit.'} Tu peux faire cette étape.</p>`;
    });

    const bVerif = actions.querySelector('[data-attente-java]');
    bVerif.addEventListener('click', async () => {
      sauver();
      zoneRes.innerHTML = '';
      if (etapeIntacte(it, editeurs, fichiers)) {
        zoneRes.appendChild(el(`<div class="resultats"><h3 class="titre-res">Tu n'as encore rien écrit pour cette étape</h3>
          <p>Écris à l'endroit marqué <code>// TODO étape ${it.num}</code> dans ${it.fichiers_etape.map((n) => `<code>${esc(n)}</code>`).join(' et ')} (onglet${it.fichiers_etape.length > 1 ? 's' : ''} marqué${it.fichiers_etape.length > 1 ? 's' : ''} ✎), puis appuie à nouveau sur « Vérifier ». Bloqué ? Le bouton « Aide » donne un indice.</p></div>`));
        return;
      }
      occuper(bVerif, true);
      try {
        const r = await Java.verifier(courants(), it.tests_java, (serie.caches || []).concat(it.tests_fichiers));
        afficherVerification(it, r, zoneRes, fichiers.map((f) => f.nom), surLigne, editeurs, fichiers);
      } catch (e) {
        zoneRes.appendChild(el(`<div class="resultats"><p class="ko">Java n'a pas pu s'exécuter : ${esc(e.message || e)}. Recharge la page si cela continue.</p></div>`));
      } finally {
        occuper(bVerif, false);
        zoneRes.scrollIntoView({ behavior: 'smooth', block: 'start' });
      }
    });
    const bApp = actions.querySelector('[data-a="app"]');
    bApp.addEventListener('click', async () => {
      sauver();
      occuper(bApp, true);
      zoneRes.innerHTML = '';
      try {
        const fs = courants();
        const r = await Java.executer(fs, 'App', '');
        zoneRes.appendChild(rendreExecution(r, fs, surLigne));
      } catch (e) {
        zoneRes.appendChild(el(`<div class="resultats"><p class="ko">Java n'a pas pu s'exécuter : ${esc(e.message || e)}</p></div>`));
      } finally {
        occuper(bApp, false);
        zoneRes.scrollIntoView({ behavior: 'smooth', block: 'start' });
      }
    });
    actions.querySelector('[data-a="aide"]').addEventListener('click', async () => {
      const niveau = C.lire('aide:' + it.id, 0);
      if (niveau >= 3) { zoneAide.lastElementChild && zoneAide.lastElementChild.scrollIntoView({ behavior: 'smooth' }); return; }
      if (niveau === 2 && !(await dialogue('Voir le corrigé ? Essaie d\'abord avec les lignes à trous : tu retiens mieux ce que tu trouves toi-même.', 'Voir le corrigé', 'Je continue'))) return;
      C.ecrire('aide:' + it.id, niveau + 1);
      montrerAideEtape(it, zoneAide, niveau + 1, editeurs, fichiers, sauver, true);
    });
    actions.querySelector('[data-a="reinit"]').addEventListener('click', async () => {
      const noms = it.fichiers_etape.map((n) => '« ' + n + ' »').join(' et ');
      if (!(await dialogue(`Remettre ${noms} comme au début de l'étape ${it.num} ? Ce que tu as écrit dans ${it.fichiers_etape.length > 1 ? 'ces fichiers' : 'ce fichier'} est effacé ; les étapes d'avant y sont remplies avec le corrigé.`, 'Remettre', 'Annuler'))) return;
      for (const n of it.fichiers_etape) C.ecrire('f:' + n, fichierAuDebut(n, it.num));
      C.effacer('aide:' + it.id);
      rendre();
    });
    const niveau = C.lire('aide:' + it.id, 0);
    for (let n = 1; n <= niveau; n++) montrerAideEtape(it, zoneAide, n, editeurs, fichiers, sauver, false);
  }

  const AIDES_ETAPE = ['Indice', 'Les lignes à trous', 'Corrigé'];
  function montrerAideEtape(it, zone, n, editeurs, fichiers, sauver, defiler) {
    let corps = '';
    if (n === 1) corps = md(it.indice);
    else if (n === 2) corps = `<p>Les lignes à écrire, avec des trous <code>____</code> à remplir :</p><pre class="code">${esc(it.aide)}</pre>`;
    else corps = it.corrige.map((c) => `<div class="sol"><div class="sol-nom">${esc(c.nom)}</div><pre class="code">${esc(c.code)}</pre></div>`).join('') +
      '<button type="button" class="btn secondaire" data-ecrire>Écrire le corrigé dans le projet</button>';
    const b = el(`<div class="bloc aide aide-${n}"><h3>${AIDES_ETAPE[n - 1]}</h3>${corps}${n < 3 ? `<p class="note">Encore bloqué ? Appuie à nouveau sur « Aide » pour : ${AIDES_ETAPE[n].toLowerCase()}.</p>` : ''}</div>`);
    const ecrire = b.querySelector('[data-ecrire]');
    if (ecrire) ecrire.addEventListener('click', async () => {
      const nb = remplirAvecCorrige([it], editeurs, fichiers);
      if (nb) {
        sauver();
        dialogue(`Le corrigé est écrit à ${nb > 1 ? 'ses ' + nb + ' endroits' : 'sa place'}. Appuie sur « Vérifier ».`, 'OK');
      } else {
        dialogue('Tu as déjà modifié cet endroit : recopie le corrigé à la main, ou appuie sur ↺ pour repartir du début de l\'étape.', 'OK');
      }
    });
    zone.appendChild(b);
    if (defiler) b.scrollIntoView({ behavior: 'smooth', block: 'start' });
  }

  /* ------------------------------------------------------------ prédiction */
  function rendrePrediction(ex) {
    const page = el('<section class="page exercice-page prediction"></section>');
    page.appendChild(enTete(ex));
    page.appendChild(el(`<div class="bloc consigne">${md(ex.consigne)}</div>`));
    const prog = el('<div class="bloc"><h3>Le programme</h3></div>');
    new Editeur(prog, { valeur: ex.programme, lectureSeule: true, etiquette: 'Programme à lire', lignes: 8 });
    page.appendChild(prog);
    const sauve = C.lire('code:' + ex.id, null);
    const nbLignes = (ex.sortie_attendue || '').replace(/\n$/, '').split('\n').length;
    const zp = el(`<div class="bloc"><h3>Ta prédiction</h3><p class="note">Une ligne par ligne affichée (${nbLignes} lignes).</p>
      <textarea class="prediction-zone" rows="${nbLignes + 1}" autocapitalize="off" autocorrect="off" spellcheck="false" aria-label="Ta prédiction"></textarea></div>`);
    const ta = zp.querySelector('textarea');
    ta.value = sauve && sauve.prediction ? sauve.prediction : '';
    ta.addEventListener('input', () => { C.ecrire('code:' + ex.id, { prediction: ta.value }); if (!etat[ex.id]) { etat[ex.id] = 'essaye'; sauverEtat(); } });
    page.appendChild(zp);
    const actions = el(`<div class="actions barre-actions"><button type="button" class="btn principal grand" data-attente-java>Vérifier<span class="sous"></span></button>
      <button type="button" class="btn secondaire" data-a="aide">Aide</button></div>`);
    page.appendChild(actions);
    const zoneAide = el('<div class="zone-aide"></div>');
    page.appendChild(zoneAide);
    const zoneRes = el('<div class="zone-resultats" aria-live="polite"></div>');
    page.appendChild(zoneRes);
    page.appendChild(navBas(ex));
    vue.appendChild(page);
    const b = actions.querySelector('[data-attente-java]');
    majBoutonAttente(b);
    b.addEventListener('click', async () => {
      if (!ta.value.trim()) { dialogue('Écris d\'abord ta prédiction : une ligne par ligne affichée.', 'OK'); return; }
      occuper(b, true);
      zoneRes.innerHTML = '';
      try {
        const classe = ex.programme_classe.split('/').pop();
        const r = await Java.executer([{ nom: classe + '.java', code: ex.programme }], classe, '');
        if (r.etape !== 'execution') throw new Error('le programme ne compile pas');
        const reel = r.sortie.replace(/\s+$/, '').split('\n').map((l) => l.replace(/\s+$/, ''));
        const pred = ta.value.replace(/\r/g, '').replace(/\s+$/, '').split('\n').map((l) => l.replace(/\s+$/, '').replace(/^\s+/, ''));
        const n = Math.max(reel.length, pred.length);
        let bons = 0;
        let lignes = '';
        for (let i = 0; i < n; i++) {
          const ok = reel[i] !== undefined && pred[i] === reel[i];
          if (ok) bons++;
          lignes += `<tr class="${ok ? 'ok' : 'ko'}"><td>${i + 1}</td><td><code>${esc(pred[i] === undefined ? '(rien)' : pred[i])}</code></td><td><code>${esc(reel[i] === undefined ? '(rien)' : reel[i])}</code></td><td>${ok ? '✓' : '✗'}</td></tr>`;
        }
        const gagne = bons === n && reel.length === pred.length;
        etat[ex.id] = gagne ? 'reussi' : (etat[ex.id] === 'reussi' ? 'reussi' : 'essaye');
        sauverEtat();
        const box = el(`<div class="resultats ${gagne ? 'gagne' : ''}"><h3 class="titre-res ${gagne ? 'ok' : 'ko'}">${gagne ? '✓ Bravo, prédiction exacte' : `${bons}/${n} lignes justes`}</h3>
          <table class="comparaison"><thead><tr><th>#</th><th>Ta prédiction</th><th>Sortie réelle</th><th></th></tr></thead><tbody>${lignes}</tbody></table>
          ${gagne ? '' : '<p class="note">Relis les lignes en rouge avec l\'indice et la décomposition (bouton « Aide »).</p>'}</div>`);
        if (gagne) {
          const suiv = items[items.indexOf(ex) + 1];
          if (suiv) box.appendChild(el(`<a class="btn principal" href="#${lien(suiv.id)}">Continuer : ${esc(libelle(suiv))} ›</a>`));
        }
        zoneRes.appendChild(box);
      } catch (e) {
        zoneRes.appendChild(el(`<div class="resultats"><p class="ko">Java n'a pas pu lancer le programme : ${esc(e.message || e)}</p></div>`));
      } finally {
        occuper(b, false);
        zoneRes.scrollIntoView({ behavior: 'smooth', block: 'start' });
      }
    });
    actions.querySelector('[data-a="aide"]').addEventListener('click', () => aideSuivante(ex, zoneAide, [], []));
    const niveau = C.lire('aide:' + ex.id, 0);
    for (let n = 1; n <= niveau; n++) montrerAide(ex, zoneAide, n, [], [], false);
  }

  /* ------------------------------------------------------------ code libre */
  const MODELES = [
    { nom: 'Bonjour', fichiers: ['public class Main {\n    public static void main(String[] args) {\n        System.out.println("Bonjour !");\n    }\n}\n'] },
    { nom: 'Lire une saisie (Scanner)', fichiers: ['import java.util.Scanner;\n\npublic class Main {\n    public static void main(String[] args) {\n        Scanner sc = new Scanner(System.in);\n        String prenom = sc.nextLine();\n        int age = sc.nextInt();\n        System.out.println("Bonjour " + prenom + ", tu as " + age + " ans.");\n    }\n}\n'], entree: 'Nas\n30\n' },
    { nom: 'Deux fichiers : App + Livre (comme en TP)', fichiers: [
      'public class App {\n    public static void main(String[] args) {\n        Livre livre = new Livre("Dune", 412);\n        livre.emprunter();\n        System.out.println(livre);\n        System.out.println("Disponible ? " + livre.isDisponible());\n    }\n}\n',
      'public class Livre {\n    private String titre;\n    private int pages;\n    private boolean disponible;\n\n    public Livre(String titre, int pages) {\n        this.titre = titre;\n        this.pages = pages;\n        this.disponible = true;\n    }\n\n    public void emprunter() {\n        disponible = false;\n    }\n\n    public boolean isDisponible() {\n        return disponible;\n    }\n\n    @Override\n    public String toString() {\n        return titre + " (" + pages + " pages)";\n    }\n}\n'] },
    { nom: 'Une classe dans le même fichier', fichiers: ['public class Main {\n    public static void main(String[] args) {\n        Compte a = new Compte("Martin", 100);\n        a.deposer(25);\n        System.out.println(a);\n    }\n}\n\nclass Compte {\n    private String titulaire;\n    private double solde;\n\n    public Compte(String titulaire, double solde) {\n        this.titulaire = titulaire;\n        this.solde = solde;\n    }\n\n    public void deposer(double montant) {\n        solde = solde + montant;\n    }\n\n    @Override\n    public String toString() {\n        return titulaire + " : " + solde + " €";\n    }\n}\n'] },
    { nom: 'Une liste', fichiers: ['import java.util.ArrayList;\nimport java.util.List;\n\npublic class Main {\n    public static void main(String[] args) {\n        List<String> villes = new ArrayList<>();\n        villes.add("Toulouse");\n        villes.add("Versailles");\n        for (String v : villes) {\n            System.out.println(v.toUpperCase());\n        }\n        System.out.println(villes.size() + " villes");\n    }\n}\n'] },
  ];

  function lireLibre() {
    const s = S.lire('libre', null);
    if (!s) return { fichiers: [{ code: MODELES[0].fichiers[0] }], entree: '', actif: 0 };
    if (s.code != null && !s.fichiers) return { fichiers: [{ code: s.code }], entree: s.entree || '', actif: 0 };  // ancien format
    if (!s.fichiers || !s.fichiers.length) s.fichiers = [{ code: MODELES[0].fichiers[0] }];
    return s;
  }
  function ecrireLibre(o) { S.ecrire('libre', o); }

  function rendreLibre() {
    const etatLibre = lireLibre();
    const page = el(`<section class="page libre">
      <h1>Code libre</h1>
      <p class="note">Écris n'importe quel programme Java 11 et exécute-le. Un fichier par classe <code>public</code> (comme en TP), ou plusieurs classes dans un même fichier : c'est la classe qui contient <code>main</code> qui est lancée.</p>
      <div class="ligne-modeles"><label for="modele">Partir d'un modèle :</label>
        <select id="modele"><option value="">—</option>${MODELES.map((m, i) => `<option value="${i}">${esc(m.nom)}</option>`).join('')}</select></div>
    </section>`);
    const onglets = el('<div class="fichiers" role="tablist"></div>');
    page.appendChild(onglets);
    page.appendChild(barreEditeur());
    const zoneEd = el('<div class="zone-editeurs"></div>');
    page.appendChild(zoneEd);
    const entree = el(`<details class="bloc entree" ${etatLibre.entree ? 'open' : ''}><summary>Entrée (pour Scanner)</summary>
      <p class="note">Ce que le programme lira avec <code>Scanner</code>, une valeur par ligne.</p>
      <textarea rows="3" autocapitalize="off" autocorrect="off" spellcheck="false" aria-label="Entrée du programme"></textarea></details>`);
    const taEntree = entree.querySelector('textarea');
    taEntree.value = etatLibre.entree || '';
    page.appendChild(entree);
    const actions = el(`<div class="actions barre-actions"><button type="button" class="btn principal grand" data-attente-java>Exécuter<span class="sous"></span></button>
      <button type="button" class="btn secondaire" data-a="effacer">Effacer la sortie</button></div>`);
    page.appendChild(actions);
    const zoneRes = el('<div class="zone-resultats" aria-live="polite"></div>');
    page.appendChild(zoneRes);
    vue.appendChild(page);

    let editeurs = [];
    let actif = Math.min(etatLibre.actif || 0, etatLibre.fichiers.length - 1);
    function nomDe(i) { return Java.nomFichier(editeurs[i].valeur); }
    function sauver() {
      ecrireLibre({ fichiers: editeurs.map((e) => ({ code: e.valeur })), entree: taEntree.value, actif });
    }
    function dessinerOnglets() {
      onglets.innerHTML = editeurs.map((e, i) => `<button type="button" role="tab" class="${i === actif ? 'actif' : ''}" data-i="${i}">${esc(nomDe(i))}${editeurs.length > 1 ? `<span class="fermer" data-fermer="${i}" aria-label="Supprimer ce fichier">×</span>` : ''}</button>`).join('') +
        '<button type="button" class="ajouter" data-ajouter="1" aria-label="Ajouter un fichier">+ Fichier</button>';
      zoneEd.querySelectorAll('.panneau').forEach((p, i) => { p.hidden = i !== actif; });
    }
    function ajouterEditeur(code) {
      const box = el('<div class="panneau"></div>');
      zoneEd.appendChild(box);
      const ed = new Editeur(box, {
        valeur: code, etiquette: 'Ton programme', lignes: 16,
        surChangement: () => { sauver(); const i = editeurs.indexOf(ed); const b = onglets.querySelector(`[data-i="${i}"]`); if (b && b.firstChild) b.firstChild.textContent = nomDe(i); },
      });
      editeurs.push(ed);
      return ed;
    }
    function remplacerTout(codes) {
      zoneEd.innerHTML = '';
      editeurs = [];
      codes.forEach((c) => ajouterEditeur(c));
      actif = 0;
      dessinerOnglets();
      sauver();
    }
    etatLibre.fichiers.forEach((f) => ajouterEditeur(f.code));
    dessinerOnglets();
    taEntree.addEventListener('input', () => sauver());

    onglets.addEventListener('click', async (e) => {
      const fermer = e.target.closest('[data-fermer]');
      if (fermer) {
        const i = +fermer.dataset.fermer;
        if (!(await dialogue(`Supprimer le fichier \`${nomDe(i)}\` ?`, 'Supprimer', 'Annuler'))) return;
        editeurs[i].racine.parentElement.remove();
        editeurs.splice(i, 1);
        actif = Math.max(0, Math.min(actif, editeurs.length - 1));
        dessinerOnglets();
        sauver();
        return;
      }
      if (e.target.closest('[data-ajouter]')) {
        const noms = editeurs.map((x, i) => nomDe(i));
        let n = 2;
        while (noms.includes(`Classe${n}.java`)) n++;
        ajouterEditeur(`public class Classe${n} {\n\n}\n`);
        actif = editeurs.length - 1;
        dessinerOnglets();
        sauver();
        return;
      }
      const b = e.target.closest('[data-i]');
      if (b) { actif = +b.dataset.i; dessinerOnglets(); sauver(); }
    });

    const bouton = actions.querySelector('[data-attente-java]');
    majBoutonAttente(bouton);
    bouton.addEventListener('click', async () => {
      sauver();
      const fs = editeurs.map((e, i) => ({ nom: nomDe(i), code: e.valeur }));
      zoneRes.innerHTML = '';
      const doublon = fs.find((f, i) => fs.findIndex((g) => g.nom === f.nom) !== i);
      if (doublon) {
        zoneRes.appendChild(el(`<div class="resultats"><p class="ko">Deux fichiers s'appellent <code>${esc(doublon.nom)}</code> : chaque classe <code>public</code> doit avoir un nom différent.</p></div>`));
        return;
      }
      if (!fs.some((f) => /static\s+void\s+main\s*\(/.test(f.code))) {
        zoneRes.appendChild(el('<div class="resultats"><p class="ko">Aucune méthode <code>public static void main(String[] args)</code> : Java ne sait pas par où commencer. Ajoute-la dans une de tes classes.</p></div>'));
        return;
      }
      occuper(bouton, true);
      try {
        const r = await Java.executer(fs, principale(fs), taEntree.value);
        if (r.etape === 'compilation') {
          editeurs.forEach((ed, i) => ed.marquer(r.erreurs.filter((x) => x.fichier === fs[i].nom).map((x) => x.ligne)));
          zoneRes.appendChild(blocErreurs(r.erreurs, fs, (f, l) => {
            const i = fs.findIndex((x) => x.nom === f);
            if (i < 0) return;
            actif = i;
            dessinerOnglets();
            editeurs[i].marquer([l]);
            editeurs[i].allerLigne(l);
          }));
        } else {
          zoneRes.appendChild(rendreExecution(r, fs));
        }
      } catch (err) {
        zoneRes.appendChild(el(`<div class="resultats"><p class="ko">Java n'a pas pu s'exécuter : ${esc(err.message || err)}</p></div>`));
      } finally {
        occuper(bouton, false);
        zoneRes.scrollIntoView({ behavior: 'smooth', block: 'start' });
      }
    });
    actions.querySelector('[data-a="effacer"]').addEventListener('click', () => { zoneRes.innerHTML = ''; });
    page.querySelector('#modele').addEventListener('change', async (e) => {
      const i = e.target.value;
      if (i === '') return;
      const m = MODELES[+i];
      const actuel = editeurs.map((x) => x.valeur).join('\n');
      const estModele = MODELES.some((mm) => mm.fichiers.join('\n') === actuel);
      if (actuel.trim() && !estModele) {
        if (!(await dialogue(`Remplacer ton programme par le modèle « ${m.nom} » ?`, 'Remplacer', 'Annuler'))) { e.target.value = ''; return; }
      }
      remplacerTout(m.fichiers);
      taEntree.value = m.entree || '';
      if (m.entree) entree.open = true;
      sauver();
      e.target.value = '';
    });
  }

  /* ------------------------------------------------------------ mémo & aide */
  function rendreAide() {
    const page = el(`<section class="page aide-page">
      <h1>Mémo &amp; aide</h1>
      ${cours.projet ? `<div class="bloc"><h3>Comment ça marche (projet guidé)</h3><ul>
        <li><b>Une étape</b> : lis le sujet et « En clair », va à l'endroit marqué <code>// TODO étape N</code> (bouton « Aller au TODO »), écris, puis <b>Vérifier</b>.</li>
        <li>Les fichiers sont <b>communs à toutes les étapes</b> : ce que tu écris reste pour les suivantes. <b>Lancer App</b> exécute le programme complet.</li>
        <li><b>Aide</b> : indice, puis les lignes à trous, puis le corrigé (que tu peux écrire dans le projet d'un appui).</li>
        <li>Pour décommenter des lignes : sélectionne-les, puis touche <code>//</code> de la barre de symboles.</li>
      </ul></div>` : ''}
      <div class="bloc"><h3>Comment ça marche</h3><ul>
        <li><b>Exercices</b> : lis la consigne, complète le code dans l'onglet modifiable (entre « Votre code ici » et « Fin de votre code »), puis appuie sur <b>Vérifier</b>. Java compile ton code et lance les tests, directement dans ton téléphone.</li>
        <li><b>Aide</b> : chaque appui révèle un niveau de plus : indice, décomposition, erreur fréquente, puis la solution.</li>
        <li><b>Notions</b> (📘) : le cours, avec des exemples que tu peux exécuter et modifier.</li>
        <li><b>Code libre</b> : écris et exécute n'importe quel programme.</li>
        <li>Ton code et ta progression sont enregistrés automatiquement dans ce navigateur.</li>
        <li>La barre de symboles (<code>{ } ( ) ;</code>…) apparaît au-dessus du clavier dès que tu écris du code.</li>
        <li>La première ouverture télécharge Java (quelques dizaines de Mo) : prévois du Wi-Fi et un peu de patience. Les suivantes sont plus rapides.</li>
      </ul></div>
      ${cours.projet ? `<div class="bloc"><h3>Le projet</h3>${md(serie.intro || '')}</div>` : `<div class="bloc"><h3>Mémo de la série</h3><pre class="code">${esc(serie.memo || '')}</pre></div>
      <div class="bloc"><h3>Je sais faire</h3>${md(serie.je_sais || '')}</div>`}
      <div class="bloc"><h3>Réglages</h3>
        <div class="reglage"><span>Taille du code</span><span><button type="button" class="btn secondaire" data-t="-1" aria-label="Plus petit">A−</button> <button type="button" class="btn secondaire" data-t="1" aria-label="Plus grand">A+</button></span></div>
        <div class="reglage"><span>Recommencer ${cours.projet ? 'tout le projet' : 'toute la série'} (${esc(cours.court)})</span><button type="button" class="btn danger" data-a="raz">Tout effacer</button></div>
      </div>
      <p class="note">Java 11 tourne dans ton navigateur grâce à CheerpJ (gratuit pour un usage personnel). Rien n'est envoyé sur un serveur : ton code reste sur ton téléphone.</p>
    </section>`);
    page.querySelectorAll('[data-t]').forEach((b) => b.addEventListener('click', () => changerTaille(+b.dataset.t)));
    page.querySelector('[data-a="raz"]').addEventListener('click', async () => {
      if (!(await dialogue(`Effacer tout ton code et ta progression dans « ${cours.court} · ${cours.titre} » ? Les autres cours ne changent pas. C'est définitif.`, 'Tout effacer', 'Annuler'))) return;
      try {
        // seulement les clés de ce cours (la série 4 : code:…, aide:…, etat, dernier, sans préfixe)
        const p = PREFIXE + cours.prefixe;
        const duCours = (k) => (cours.prefixe ? k.startsWith(p) : (k.startsWith(PREFIXE + 'code:') || k.startsWith(PREFIXE + 'aide:') || k === PREFIXE + 'etat' || k === PREFIXE + 'dernier'));
        Object.keys(localStorage).filter(duCours).forEach((k) => localStorage.removeItem(k));
      } catch (e) { /* rien */ }
      etat = {};
      aller('liste');
    });
    vue.appendChild(page);
  }

  function appliquerPrefs() {
    const p = S.lire('prefs', {});
    document.documentElement.style.setProperty('--taille-code', (p.taille || 16) + 'px');
    document.body.classList.toggle('retour-ligne', !!p.retour);
    document.querySelectorAll('[data-pref="retour"]').forEach((b) => {
      b.setAttribute('aria-pressed', p.retour ? 'true' : 'false');
      b.textContent = p.retour ? '↵ Lignes coupées' : '↔ Lignes entières';
    });
    if (window.Editeur) Editeur.reajuster();
  }

  function changerTaille(delta) {
    const p = S.lire('prefs', {});
    p.taille = Math.max(12, Math.min(22, (p.taille || 16) + delta));
    S.ecrire('prefs', p);
    appliquerPrefs();
  }

  /* Petite barre au-dessus de l'éditeur : couper les longues lignes, taille du code. */
  function barreEditeur() {
    const b = el(`<div class="barre-editeur">
      <button type="button" class="btn secondaire mini" data-pref="retour" aria-pressed="false">↔ Lignes entières</button>
      <button type="button" class="btn secondaire mini" data-taille="-1" aria-label="Code plus petit">A−</button>
      <button type="button" class="btn secondaire mini" data-taille="1" aria-label="Code plus grand">A+</button></div>`);
    b.querySelector('[data-pref]').addEventListener('click', () => {
      const p = S.lire('prefs', {});
      p.retour = !p.retour;
      S.ecrire('prefs', p);
      appliquerPrefs();
    });
    b.querySelectorAll('[data-taille]').forEach((x) => x.addEventListener('click', () => changerTaille(+x.dataset.taille)));
    setTimeout(appliquerPrefs, 0);
    return b;
  }

  /* ------------------------------------------------------------ premier lancement */
  async function bienvenue() {
    if (S.lire('intro', false)) return;
    await dialogue('Bienvenue ! Ici tu écris du vrai Java, compilé et testé dans ton téléphone. **La première ouverture télécharge Java** (environ 15 Mo) : la barre verte en haut montre la progression. Garde Safari ouvert pendant ce temps. Si elle ne bouge plus pendant 30 s, un bouton « Relancer » apparaît. Ensuite : lis la consigne, complète le code, appuie sur **Vérifier**. Le bouton **Aide** donne un indice, puis plus si besoin.', 'C\'est parti');
    S.ecrire('intro', true);
  }

  /* ------------------------------------------------------------ démarrage */
  async function demarrer() {
    appliquerPrefs();
    BarreSymboles.init();
    Java.demarrer().catch(() => { /* affiché par la pastille */ });
    try {
      await chargerCours(S.lire('cours', 'serie4'));
    } catch (e) {
      try { await chargerCours('serie4'); } catch (e2) {
        vue.innerHTML = '<section class="page"><p class="ko">Impossible de charger les exercices. Vérifie ta connexion puis recharge la page.</p></section>';
        return;
      }
    }
    rendre();
    bienvenue();
  }

  demarrer();
})();
