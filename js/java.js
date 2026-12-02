/* Moteur Java de java-mobile : CheerpJ (JVM Java 11 en WebAssembly) + javac intégré.
   Tout tourne dans le navigateur ; rien n'est envoyé nulle part. */
(function () {
  'use strict';

  const LIB_VERSION = 'v4';
  const LIB_DIR = '/files/jm-lib-' + LIB_VERSION + '/';
  const LIB_FILES = ['Verif.java', '_G.java', 'Lanceur.java'];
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

  /* -------- garde-fou : ajoute _G.t(); au début du corps de chaque boucle -------- */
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
        if ((mot === 'while' || mot === 'for') && !estId(avant) && avant !== '.') {
          let k = i;
          while (k < n && /\s/.test(src[k])) k++;
          if (src[k] === '(') {
            let prof = 0, m = k;
            for (; m < n; m++) {
              const ch = src[m];
              if (ch === '"' || ch === "'") { m = finChaine(m, ch) - 1; continue; }
              if (ch === '(') prof++;
              else if (ch === ')') { prof--; if (prof === 0) break; }
            }
            let q = m + 1;
            while (q < n && /\s/.test(src[q])) q++;
            if (m < n && src[q] === '{') { out += src.slice(i, q + 1) + ' _G.t();'; i = q + 1; }
          }
        } else if (mot === 'do' && !estId(avant) && avant !== '.') {
          let k = i;
          while (k < n && /\s/.test(src[k])) k++;
          if (src[k] === '{') { out += src.slice(i, k + 1) + ' _G.t();'; i = k + 1; }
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
    const re = /^\/str\/(.+?\.java):(\d+): (error|warning|erreur|avertissement): (.*)$/;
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
      e.fichier = e.fichier.replace(/^src_/, '');
    }
    return erreurs.filter((e) => e.grave);
  }
  Java.lireErreurs = lireErreurs;

  /* -------- démarrage -------- */
  Java.demarrer = function () {
    if (initPromise) return initPromise;
    Java.etat = 'chargement';
    Java.debutChargement = performance.now();
    signaler();
    initPromise = (async () => {
      try {
        if (typeof cheerpjInit !== 'function') throw new Error('Le moteur Java (CheerpJ) ne s\'est pas chargé : vérifie ta connexion internet, puis recharge la page.');
        await cheerpjInit({ version: 11, status: 'none' });
        const sources = await Promise.all(LIB_FILES.map(async (f) => {
          const r = await fetch('java/' + f, { cache: 'no-cache' });
          if (!r.ok) throw new Error('fichier ' + f + ' introuvable');
          return [f, await r.text()];
        }));
        for (const [f, s] of sources) ecrireStr(f, s);
        viderConsole();
        const code = await cheerpjRunMain('com.sun.tools.javac.Main', '', '-encoding', 'UTF-8', '-nowarn', '-d', LIB_DIR,
          ...LIB_FILES.map((f) => '/str/' + f));
        if (code !== 0) throw new Error('compilation de la bibliothèque impossible : ' + lireConsole().slice(0, 300));
        viderConsole();
        Java.etat = 'pret';
        Java.dureeChargement = Math.round((performance.now() - Java.debutChargement) / 1000);
        signaler();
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

  /* Compile une liste de fichiers {nom, code, garde}. Renvoie {ok, erreurs, brut, dossier, ms}. */
  async function compiler(fichiers, dossier) {
    const chemins = [];
    for (const f of fichiers) {
      const code = f.garde ? instrumenter(f.code) : f.code;
      ecrireStr(f.nom, code);
      ecrireStr('src_' + f.nom, f.code);
      chemins.push('/str/' + f.nom);
    }
    viderConsole();
    const t0 = performance.now();
    const code = await cheerpjRunMain('com.sun.tools.javac.Main', '', '-encoding', 'UTF-8', '-nowarn', '-g:none',
      '-cp', LIB_DIR, '-d', dossier, ...chemins);
    const brut = lireConsole();
    const ms = Math.round(performance.now() - t0);
    return { ok: code === 0, erreurs: code === 0 ? [] : lireErreurs(brut), brut, dossier, ms };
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
  Java.verifier = function (fichiers, testsJava) {
    return enFile(async () => {
      await Java.demarrer();
      const dossier = nouveauDossier();
      const t0 = performance.now();
      const comp = await compiler(fichiers.map((f) => ({ nom: f.nom, code: f.code, garde: true }))
        .concat([{ nom: 'Tests.java', code: testsJava, garde: false }]), dossier);
      if (!comp.ok) return { etape: 'compilation', erreurs: comp.erreurs, brut: comp.brut, ms: Math.round(performance.now() - t0) };
      viderConsole();
      const exit = await cheerpjRunMain('Tests', dossier + ':' + LIB_DIR, dossier);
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
      const comp = await compiler(fichiers.map((f) => ({ nom: f.nom, code: f.code, garde: true })), dossier);
      if (!comp.ok) return { etape: 'compilation', erreurs: comp.erreurs, brut: comp.brut, ms: Math.round(performance.now() - t0) };
      const fichierEntree = entree ? '/str/jm_entree.txt' : '';
      if (entree) ecrireStr('jm_entree.txt', entree.endsWith('\n') ? entree : entree + '\n');
      viderConsole();
      await cheerpjRunMain('Lanceur', dossier + ':' + LIB_DIR, classePrincipale, fichierEntree, dossier);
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
