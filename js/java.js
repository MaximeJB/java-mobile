/* Moteur Java de java-mobile : CheerpJ (JVM Java 11 en WebAssembly) + javac intégré.
   Tout tourne dans le navigateur ; rien n'est envoyé nulle part. */
(function () {
  'use strict';

  const LIB_VERSION = 'v6';
  const LIB_DIR = '/files/jm-lib-' + LIB_VERSION + '/';
  const LIB_FILES = ['Verif.java', '_G.java', 'Lanceur.java', 'Javac.java', 'JUnit.java',
    'junit/Test.java', 'junit/DisplayName.java', 'junit/Order.java', 'junit/Tag.java', 'junit/Tags.java',
    'junit/TestMethodOrder.java', 'junit/MethodOrderer.java', 'junit/Assertions.java'];
  const base = (f) => f.slice(f.lastIndexOf('/') + 1);
  const enc = new TextEncoder();

  const Java = {
    etat: 'attente',          // attente | chargement | pret | erreur
    debutChargement: 0,
    erreurInit: null,
    ecouteurs: [],
    version: '',
  };

  let file = Promise.resolve();   // une seule exécution Java à la fois
  let initPromise = null;

  function signaler() { Java.ecouteurs.forEach((f) => { try { f(Java.etat); } catch (e) { /* rien */ } }); }
  Java.surEtat = function (f) { Java.ecouteurs.push(f); f(Java.etat); };

  function consoleEl() { return document.getElementById('console'); }
  function viderConsole() { consoleEl().textContent = ''; }
  function lireConsole() { return consoleEl().textContent; }

  function ecrireStr(nom, contenu) {
    cheerpOSAddStringFile('/str/' + nom, enc.encode(contenu));
  }

  /* -------- garde-fou contre les boucles infinies --------
     Chaque condition de boucle devient « jm._G.c() && (condition) » ; jm._G.c() compte les tours et
     arrête le programme au-delà de quelques secondes. Les boucles « while (true) » et « for (;;) »
     (condition constante) reçoivent jm._G.t(); au début de leur corps. Rien n'est ajouté en fin de ligne :
     les numéros de ligne restent ceux de l'élève. */
  function instrumenter(src) {
    const n = src.length;
    const estId = (c) => /[A-Za-z0-9_$]/.test(c);
    let out = '';
    let i = 0;
    function finChaine(j, q) { // j pointe sur le guillemet ouvrant
      j++;
      while (j < n && src[j] !== q && src[j] !== '\n') { if (src[j] === '\\') j++; j++; }
      return Math.min(j + 1, n);
    }
    function sauterBlancs(k) {
      for (;;) {
        while (k < n && /\s/.test(src[k])) k++;
        if (src[k] === '/' && src[k + 1] === '/') { const j = src.indexOf('\n', k); k = j < 0 ? n : j; continue; }
        if (src[k] === '/' && src[k + 1] === '*') { const j = src.indexOf('*/', k + 2); k = j < 0 ? n : j + 2; continue; }
        return k;
      }
    }
    // k : position de « ( » ; renvoie la position de la « ) » associée et les « ; » de premier niveau
    function parentheses(k) {
      let prof = 0;
      const pointsVirgules = [];
      for (let m = k; m < n; m++) {
        const ch = src[m];
        if (ch === '"' || ch === "'") { m = finChaine(m, ch) - 1; continue; }
        if (ch === '/' && src[m + 1] === '/') { const j = src.indexOf('\n', m); m = (j < 0 ? n : j) - 1; continue; }
        if (ch === '/' && src[m + 1] === '*') { const j = src.indexOf('*/', m + 2); m = (j < 0 ? n : j + 2) - 1; continue; }
        if (ch === '(' || ch === '{' || ch === '[') prof++;
        else if (ch === ')' || ch === '}' || ch === ']') { prof--; if (prof === 0) return { fin: m, pv: pointsVirgules }; }
        else if (ch === ';' && prof === 1) pointsVirgules.push(m);
      }
      return null;
    }
    const constante = (c) => /^\s*(true)?\s*$/.test(c);
    while (i < n) {
      const c = src[i];
      if (c === '/' && src[i + 1] === '/') { const j = src.indexOf('\n', i); const e = j < 0 ? n : j; out += src.slice(i, e); i = e; continue; }
      if (c === '/' && src[i + 1] === '*') { const j = src.indexOf('*/', i + 2); const e = j < 0 ? n : j + 2; out += src.slice(i, e); i = e; continue; }
      if (c === '"' || c === "'") { const e = finChaine(i, c); out += src.slice(i, e); i = e; continue; }
      if (estId(c)) {
        let j = i;
        while (j < n && estId(src[j])) j++;
        const mot = src.slice(i, j);
        const avant = i > 0 ? src[i - 1] : '';
        out += mot;
        i = j;
        const motCle = !estId(avant) && avant !== '.';
        if ((mot === 'while' || mot === 'for') && motCle) {
          const k = sauterBlancs(i);
          if (src[k] !== '(') continue;
          const p = parentheses(k);
          if (!p) continue;
          const q = sauterBlancs(p.fin + 1);
          const corpsAccolade = src[q] === '{';
          if (mot === 'while') {
            const cond = src.slice(k + 1, p.fin);
            if (constante(cond)) {
              if (corpsAccolade) { out += src.slice(i, q + 1) + ' jm._G.t();'; i = q + 1; }
            } else {
              out += src.slice(i, k + 1) + 'jm._G.c() && (' + cond + ')' + src.slice(p.fin, p.fin + 1);
              i = p.fin + 1;
            }
          } else if (p.pv.length === 2) {
            const a = p.pv[0], b = p.pv[1];
            const cond = src.slice(a + 1, b);
            if (constante(cond)) {
              if (corpsAccolade) { out += src.slice(i, q + 1) + ' jm._G.t();'; i = q + 1; }
            } else {
              out += src.slice(i, a + 1) + ' jm._G.c() && (' + cond + ')' + src.slice(b, p.fin + 1);
              i = p.fin + 1;
            }
          } else if (corpsAccolade) { // for (Type x : collection) {
            out += src.slice(i, q + 1) + ' jm._G.t();';
            i = q + 1;
          }
          continue;
        }
        if (mot === 'do' && motCle) {
          const k = sauterBlancs(i);
          if (src[k] === '{') { out += src.slice(i, k + 1) + ' jm._G.t();'; i = k + 1; }
        }
        continue;
      }
      out += c;
      i++;
    }
    return out;
  }
  Java.instrumenter = instrumenter;

  /* -------- lecture des erreurs de javac -------- */
  function lireErreurs(sortie) {
    const lignes = sortie.replace(/\r/g, '').split('\n');
    const erreurs = [];
    let cur = null;
    const re = /^(\/.+?\.java):(\d+): (error|warning|erreur|avertissement): (.*)$/;
    for (const l of lignes) {
      const m = l.match(re);
      if (m) {
        cur = { fichier: m[1], ligne: parseInt(m[2], 10), grave: m[3] === 'error' || m[3] === 'erreur', message: m[4], suite: [] };
        erreurs.push(cur);
      } else if (cur && !/^\d+ (errors?|warnings?)$/.test(l) && !/^Note:/.test(l)) {
        cur.suite.push(l);
      }
    }
    for (const e of erreurs) {
      const sym = e.suite.find((l) => /^\s*symbol:/.test(l));
      const loc = e.suite.find((l) => /^\s*location:/.test(l));
      e.symbole = sym ? sym.replace(/^\s*symbol:\s*/, '') : '';
      e.lieu = loc ? loc.replace(/^\s*location:\s*/, '') : '';
      const autres = e.suite.filter((l) => !/^\s*(symbol|location):/.test(l));
      e.codeLigne = autres[0] || '';
      // « /files/jm-run-xxx/src/atelier/Outil.java » -> « atelier/Outil.java » (le nom du fichier dans l'app)
      const i = e.fichier.indexOf('/src/');
      e.fichier = i >= 0 ? e.fichier.slice(i + 5) : e.fichier.replace(/^\/str\/(src_)?/, '');
    }
    return erreurs.filter((e) => e.grave);
  }
  Java.lireErreurs = lireErreurs;

  /* -------- démarrage -------- */
  /* Progression du démarrage, visible dans l'interface.
     Deux choses avancent en parallèle : le téléchargement de Java (avec un vrai pourcentage)
     et la préparation de javac. « Bloqué » = rien n'a bougé depuis trop longtemps. */
  const SEUIL_TELECHARGEMENT_MS = 30000;   // aucun morceau reçu pendant 30 s
  const SEUIL_COMPILATEUR_MS = 120000;     // javac pas prêt 2 min après la fin du téléchargement
  Java.progres = { fait: 0, total: 0, telechargeFini: false, finTelechargement: 0, compilateurFini: false, dernierMouvement: 0 };

  function bouger(maj) {
    const p = Java.progres;
    const maintenant = performance.now();
    if (maj.fait != null && maj.fait !== p.fait) { p.fait = maj.fait; p.dernierMouvement = maintenant; }
    if (maj.total != null) p.total = maj.total;
    if (p.total && p.fait >= p.total && !p.telechargeFini) { p.telechargeFini = true; p.finTelechargement = maintenant; p.dernierMouvement = maintenant; }
    if (maj.compilateurFini) { p.compilateurFini = true; p.dernierMouvement = maintenant; }
    signaler();
  }

  /* L'étape affichée : d'abord le téléchargement, puis la préparation du compilateur. */
  Java.etape = function () {
    const p = Java.progres;
    if (Java.etat === 'pret') return 'pret';
    if (!p.telechargeFini && p.total) return 'telechargement';
    if (!p.total && !p.telechargeFini) return 'telechargement';
    return 'compilateur';
  };

  /* Pourcentage global : 85 % pour le téléchargement, 15 % pour javac (estimé au temps). */
  Java.pourcentage = function () {
    const p = Java.progres;
    if (Java.etat === 'pret') return 100;
    if (!p.telechargeFini) return p.total ? Math.max(2, Math.min(85, Math.round(85 * p.fait / p.total))) : 2;
    const s = (performance.now() - p.finTelechargement) / 1000;
    return Math.min(99, 85 + Math.round(14 * (1 - Math.exp(-s / 6))));
  };

  Java.bloque = function () {
    if (Java.etat !== 'chargement') return false;
    const p = Java.progres;
    const maintenant = performance.now();
    if (!p.telechargeFini) return maintenant - p.dernierMouvement > SEUIL_TELECHARGEMENT_MS;
    return maintenant - p.finTelechargement > SEUIL_COMPILATEUR_MS;
  };

  /* iOS met en pause une page en arrière-plan : on le note pour l'expliquer. */
  Java.misEnPause = false;
  document.addEventListener('visibilitychange', () => {
    if (document.hidden && Java.etat === 'chargement') Java.misEnPause = true;
    if (!document.hidden) signaler();
  });

  async function listeRessources() {
    try {
      const r = await fetch('js/ressources-java11.json', { cache: 'no-cache' });
      if (r.ok) return await r.json();
    } catch (e) { /* sans liste : chargement à la demande */ }
    return null;
  }

  Java.demarrer = function () {
    if (initPromise) return initPromise;
    Java.etat = 'chargement';
    Java.debutChargement = performance.now();
    Java.progres.dernierMouvement = Java.debutChargement;
    bouger({});
    initPromise = (async () => {
      try {
        if (typeof cheerpjInit !== 'function') throw new Error('Le moteur Java (CheerpJ) ne s\'est pas chargé : vérifie ta connexion internet, puis recharge la page.');
        const ressources = /[?&]sanspreload/.test(location.search) ? null : await listeRessources();
        const options = { version: 11, status: 'none' };
        if (ressources) {
          // tout ce dont Java a besoin est téléchargé d'un coup, en parallèle, avec une vraie progression
          options.preloadResources = ressources;
          options.preloadProgress = (fait, total) => bouger({ fait, total });
        }
        await cheerpjInit(options);
        if (!ressources) bouger({ fait: 1, total: 1 });   // sans liste : pas de pourcentage de téléchargement
        // les sources de la bibliothèque (jusqu'à 3 essais chacune : un réseau mobile perd parfois une requête)
        const charger = async (f) => {
          for (let essai = 1; ; essai++) {
            try {
              const r = await fetch('java/' + f + '?v=' + LIB_VERSION, { cache: 'no-cache' });
              if (r.ok) return [f, await r.text()];
              if (essai >= 3) throw new Error('fichier ' + f + ' introuvable (' + r.status + ')');
            } catch (e) {
              if (essai >= 3) throw e;
            }
            await new Promise((ok) => setTimeout(ok, 800 * essai));
          }
        };
        const sources = await Promise.all(LIB_FILES.map(charger));
        for (const [f, s] of sources) ecrireStr(base(f), s);
        viderConsole();
        const code = await cheerpjRunMain('com.sun.tools.javac.Main', '', '-encoding', 'UTF-8', '-nowarn', '-d', LIB_DIR,
          ...LIB_FILES.map((f) => '/str/' + base(f)));
        if (code !== 0) throw new Error('compilation de la bibliothèque impossible : ' + lireConsole().slice(0, 300));
        viderConsole();
        Java.etat = 'pret';
        Java.dureeChargement = Math.round((performance.now() - Java.debutChargement) / 1000);
        bouger({ compilateurFini: true });
      } catch (e) {
        Java.etat = 'erreur';
        Java.erreurInit = String(e && e.message ? e.message : e);
        signaler();
        throw e;
      }
    })();
    return initPromise;
  };

  function enFile(tache) {
    const p = file.then(tache, tache);
    file = p.catch(() => {});
    return p;
  }

  function nouveauDossier() {
    return '/files/jm-run-' + Date.now().toString(36) + Math.random().toString(36).slice(2, 6) + '/';
  }

  /* Une ligne « package ...; » est remplacée par une ligne vide (les numéros de ligne ne bougent pas).
     Utilisé seulement quand les tests sont dans le package par défaut (séries sans package) :
     un « package » copié depuis VS Code ne gêne alors pas. */
  function sansPackage(code) {
    return code.replace(/^([ \t]*)package\s+[\w.]+\s*;[ \t]*$/m, '$1');
  }
  Java.sansPackage = sansPackage;

  function paquet(code) {
    const propre = code.replace(/\/\*[\s\S]*?\*\//g, '').replace(/\/\/[^\n]*/g, '');
    const m = propre.match(/^\s*package\s+([\w.]+)\s*;/m);
    return m ? m[1] : '';
  }
  Java.paquet = paquet;

  /* Compile une liste de fichiers {nom, code, garde} (nom : « Livre.java » ou « atelier/Outil.java »).
     Chaque fichier va dans /str/ sous un nom unique ; jm.Javac les range dans dossier/src/ puis lance javac.
     Renvoie {ok, erreurs, brut, dossier, ms}. */
  async function compiler(fichiers, dossier, options) {
    const opts = options || {};
    const originaux = {};
    const liste = [];
    const chemins = [];
    const parBase = {};
    // Cas courant : tous les fichiers ont un nom différent -> javac lit directement /str/<Nom>.java (le plus rapide).
    // Deux fichiers du même nom dans deux packages (postale/Adresse.java et web/Adresse.java) -> jm.Javac les range
    // d'abord dans de vrais dossiers.
    const bases = fichiers.map((f) => base(f.nom));
    const direct = new Set(bases).size === bases.length;
    fichiers.forEach((f, i) => {
      const propre = f.garde && opts.sansPackage ? sansPackage(f.code) : f.code;
      const code = f.garde ? instrumenter(propre) : propre;
      originaux[f.nom] = f.code;
      ecrireStr('src_' + f.nom.replace(/\//g, '_'), f.code);
      if (direct) {
        ecrireStr(bases[i], code);
        chemins.push('/str/' + bases[i]);
        parBase[bases[i]] = f.nom;
      } else {
        ecrireStr('jm_s' + i + '.txt', code);
        liste.push('/str/jm_s' + i + '.txt\t' + f.nom);
      }
    });
    viderConsole();
    const t0 = performance.now();
    let code;
    if (direct) {
      code = await cheerpjRunMain('com.sun.tools.javac.Main', '', '-encoding', 'UTF-8', '-nowarn',
        '-cp', LIB_DIR, '-d', dossier, ...chemins);
    } else {
      ecrireStr('jm_liste.txt', liste.join('\n') + '\n');
      code = await cheerpjRunMain('jm.Javac', LIB_DIR, '/str/jm_liste.txt', dossier, LIB_DIR);
    }
    const brut = lireConsole();
    const ms = Math.round(performance.now() - t0);
    const erreurs = code === 0 ? [] : lireErreurs(brut);
    for (const e of erreurs) if (parBase[e.fichier]) e.fichier = parBase[e.fichier];
    for (const e of erreurs) {
      // la ligne montrée est celle que l'élève a écrite, sans le garde-fou ajouté
      const src = originaux[e.fichier];
      if (src != null) e.codeLigne = src.split('\n')[e.ligne - 1] || e.codeLigne;
    }
    if (code !== 0 && !erreurs.length) erreurs.push({ fichier: '', ligne: 0, grave: true, message: brut.trim().split('\n')[0] || 'compilation impossible', suite: [], symbole: '', lieu: '', codeLigne: '' });
    return { ok: code === 0, erreurs, brut, dossier, ms };
  }

  function lireResultats(sortie) {
    const tests = [];
    let fin = null;
    const autres = [];
    for (const l of sortie.replace(/\r/g, '').split('\n')) {
      if (l.startsWith('@@R\t')) {
        const p = l.split('\t');
        const dec = (s) => (s || '').replace(/\\n/g, '\n').replace(/\\\\/g, '\\');
        if (p[1] === 'FIN') fin = p[2];
        else tests.push({ statut: p[1], nom: dec(p[2]), message: dec(p[3]) });
      } else {
        autres.push(l);
      }
    }
    const affiche = autres.join('\n').replace(/^\n+|\n+$/g, '');
    return { tests, fin, affiche };
  }

  /* Vérifie un exercice : fichiers de l'élève + Tests.java. */
  /* caches : fichiers fournis que l'élève ne voit pas (outils des tests). */
  Java.verifier = function (fichiers, testsJava, caches) {
    return enFile(async () => {
      await Java.demarrer();
      const dossier = nouveauDossier();
      const t0 = performance.now();
      const pq = paquet(testsJava);
      const comp = await compiler(fichiers.map((f) => ({ nom: f.nom, code: f.code, garde: f.garde !== false }))
        .concat((caches || []).map((f) => ({ nom: f.nom, code: f.code, garde: false })))
        .concat([{ nom: 'Tests.java', code: testsJava, garde: false }]), dossier, { sansPackage: !pq });
      if (!comp.ok) return { etape: 'compilation', erreurs: comp.erreurs, brut: comp.brut, ms: Math.round(performance.now() - t0) };
      viderConsole();
      const exit = await cheerpjRunMain(pq ? pq + '.Tests' : 'Tests', dossier + ':' + LIB_DIR, dossier);
      const r = lireResultats(lireConsole());
      viderConsole();
      return { etape: 'tests', exit, tests: r.tests, fin: r.fin, affiche: r.affiche, msCompilation: comp.ms, ms: Math.round(performance.now() - t0) };
    });
  };

  /* Exécute un programme (code libre, exemple de notion, prédiction). */
  Java.executer = function (fichiers, classePrincipale, entree) {
    return enFile(async () => {
      await Java.demarrer();
      const dossier = nouveauDossier();
      const t0 = performance.now();
      const comp = await compiler(fichiers.map((f) => ({ nom: f.nom, code: f.code, garde: f.garde !== false })), dossier);
      if (!comp.ok) return { etape: 'compilation', erreurs: comp.erreurs, brut: comp.brut, ms: Math.round(performance.now() - t0) };
      // nom complet de la classe à lancer : avec son package s'il y en a un
      if (classePrincipale.indexOf('.') < 0) {
        const re = new RegExp('\\b(class|interface|enum|record)\\s+' + classePrincipale + '\\b');
        const f = fichiers.find((x) => re.test(x.code));
        const pq = f ? paquet(f.code) : '';
        if (pq) classePrincipale = pq + '.' + classePrincipale;
      }
      const fichierEntree = entree ? '/str/jm_entree.txt' : '';
      if (entree) ecrireStr('jm_entree.txt', entree.endsWith('\n') ? entree : entree + '\n');
      viderConsole();
      await cheerpjRunMain('jm.Lanceur', dossier + ':' + LIB_DIR, classePrincipale, fichierEntree, dossier);
      const brut = lireConsole().replace(/\r/g, '');
      viderConsole();
      let erreur = null;
      let fini = false;
      const garde = [];
      for (const l of brut.split('\n')) {
        if (l.startsWith('@@E\t')) erreur = l.slice(4);
        else if (l.startsWith('@@FIN\t')) fini = true;
        else garde.push(l);
      }
      let sortie = garde.join('\n');
      if (sortie.startsWith('\n')) sortie = sortie.slice(1);
      sortie = sortie.replace(/\n$/, '');
      return { etape: 'execution', sortie, erreur, fini, ms: Math.round(performance.now() - t0) };
    });
  };

  /* Trouve la classe à lancer : celle qui déclare main. */
  Java.classePrincipale = function (code) {
    const propre = code.replace(/\/\*[\s\S]*?\*\//g, '').replace(/\/\/[^\n]*/g, '');
    const re = /\bclass\s+([A-Za-z_$][\w$]*)/g;
    let m;
    const classes = [];
    while ((m = re.exec(propre))) classes.push({ nom: m[1], pos: m.index });
    const posMain = propre.search(/static\s+void\s+main\s*\(/);
    if (posMain >= 0) {
      let choix = null;
      for (const c of classes) if (c.pos < posMain) choix = c.nom;
      if (choix) return choix;
    }
    const pub = propre.match(/public\s+(?:final\s+)?class\s+([A-Za-z_$][\w$]*)/);
    if (pub) return pub[1];
    return classes.length ? classes[0].nom : 'Main';
  };

  /* Nom de fichier imposé par la classe publique. */
  Java.nomFichier = function (code) {
    const propre = code.replace(/\/\*[\s\S]*?\*\//g, '').replace(/\/\/[^\n]*/g, '');
    const pub = propre.match(/public\s+(?:final\s+|abstract\s+)?(?:class|interface|enum)\s+([A-Za-z_$][\w$]*)/);
    if (pub) return pub[1] + '.java';
    return Java.classePrincipale(code) + '.java';
  };

  window.Java = Java;
})();
