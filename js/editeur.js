/* Éditeur de code pour téléphone : textarea + numéros de ligne, indentation automatique,
   barre de symboles au-dessus du clavier. Volontairement simple pour rester fiable sur iOS. */
(function () {
  'use strict';

  const INDENT = '    ';

  function inserer(ta, texte) {
    ta.focus();
    let ok = false;
    ta._interne = true;   // nos propres insertions ne doivent pas repasser par avantSaisie
    try { ok = document.execCommand('insertText', false, texte); } catch (e) { ok = false; } finally { ta._interne = false; }
    if (!ok) {
      const d = ta.selectionStart, f = ta.selectionEnd;
      ta.setRangeText(texte, d, f, 'end');
      ta.dispatchEvent(new Event('input', { bubbles: true }));
    }
  }

  function debutLigne(v, pos) { return v.lastIndexOf('\n', pos - 1) + 1; }

  class Editeur {
    constructor(conteneur, options) {
      this.options = Object.assign({ valeur: '', lectureSeule: false, surChangement: null, lignes: 14 }, options || {});
      this.racine = document.createElement('div');
      this.racine.className = 'editeur';
      this.gouttiere = document.createElement('div');
      this.gouttiere.className = 'gouttiere';
      this.gouttiere.setAttribute('aria-hidden', 'true');
      this.zone = document.createElement('textarea');
      this.zone.className = 'zone-code';
      this.zone.spellcheck = false;
      this.zone.setAttribute('autocapitalize', 'off');
      this.zone.setAttribute('autocorrect', 'off');
      this.zone.setAttribute('autocomplete', 'off');
      this.zone.setAttribute('spellcheck', 'false');
      this.zone.setAttribute('data-gramm', 'false');
      this.zone.setAttribute('wrap', 'off');
      this.zone.setAttribute('aria-label', this.options.etiquette || 'Code Java');
      this.zone.value = this.options.valeur;
      this.zone.readOnly = !!this.options.lectureSeule;
      if (this.options.lectureSeule) this.racine.classList.add('lecture-seule');
      this.racine.appendChild(this.gouttiere);
      this.racine.appendChild(this.zone);
      conteneur.appendChild(this.racine);
      Editeur.tous.add(this);
      this.zone.setAttribute('wrap', document.body.classList.contains('retour-ligne') ? 'soft' : 'off');
      this.marques = new Set();
      this.majGouttiere();
      this.ajuster();
      this.zone.addEventListener('scroll', () => { this.gouttiere.scrollTop = this.zone.scrollTop; });
      this.zone.addEventListener('input', () => {
        this.majGouttiere();
        this.ajuster();
        if (this.marques.size) { this.marques.clear(); this.majGouttiere(); }
        if (this.options.surChangement) this.options.surChangement(this.zone.value);
      });
      this.zone.addEventListener('keydown', (e) => this.touche(e));
      this.zone.addEventListener('beforeinput', (e) => this.avantSaisie(e));
      this.zone.addEventListener('focus', () => BarreSymboles.attacher(this));
      this.zone.addEventListener('blur', () => BarreSymboles.detacher(this));
    }

    get valeur() { return this.zone.value; }
    set valeur(v) { this.zone.value = v; this.marques.clear(); this.majGouttiere(); this.ajuster(); }

    ajuster() {
      if (document.body.classList.contains('retour-ligne')) {
        // lignes coupées : la hauteur suit le texte affiché
        this.zone.style.height = 'auto';
        this.zone.style.height = (this.zone.scrollHeight + 2) + 'px';
        return;
      }
      const n = this.zone.value.split('\n').length;
      const lignes = Math.max(Math.min(this.options.lignes, n + 3), Math.min(n + 2, 60));
      this.zone.style.height = `calc(${lignes} * var(--ligne-code) + 20px)`;
      this.gouttiere.style.height = this.zone.style.height;
    }

    majGouttiere() {
      const n = this.zone.value.split('\n').length;
      let h = '';
      for (let i = 1; i <= n; i++) h += this.marques.has(i) ? `<span class="marque">${i}</span>\n` : i + '\n';
      this.gouttiere.innerHTML = h + '\n\n';
    }

    marquer(lignes) { this.marques = new Set(lignes); this.majGouttiere(); }

    allerLigne(n) {
      const lignes = this.zone.value.split('\n');
      let pos = 0;
      for (let i = 0; i < n - 1 && i < lignes.length; i++) pos += lignes[i].length + 1;
      const fin = pos + (lignes[n - 1] || '').length;
      this.zone.focus({ preventScroll: true });
      try { this.zone.setSelectionRange(pos, fin); } catch (e) { /* rien */ }
      const hLigne = parseFloat(getComputedStyle(this.zone).lineHeight) || 22;
      this.zone.scrollTop = Math.max(0, (n - 3) * hLigne);
      this.racine.scrollIntoView({ block: 'center', behavior: 'smooth' });
    }

    inserer(texte) {
      if (this.zone.readOnly) return;
      if (texte === '\t') texte = INDENT;
      inserer(this.zone, texte);
    }

    /* Commente (ou décommente) la ligne du curseur, ou toutes les lignes sélectionnées. */
    commenter() {
      const z = this.zone;
      if (z.readOnly) return;
      const v = z.value;
      const deb = debutLigne(v, z.selectionStart);
      let fin = v.indexOf('\n', Math.max(z.selectionEnd - (z.selectionEnd > z.selectionStart && v[z.selectionEnd - 1] === '\n' ? 1 : 0), deb));
      if (fin < 0) fin = v.length;
      const lignes = v.slice(deb, fin).split('\n');
      const pleines = lignes.filter((l) => l.trim());
      const decommenter = pleines.length > 0 && pleines.every((l) => /^\s*\/\//.test(l));
      const nouv = lignes.map((l) => {
        if (!l.trim()) return l;
        if (decommenter) return l.replace(/^(\s*)\/\/ ?/, '$1');
        return l.replace(/^(\s*)/, '$1// ');
      }).join('\n');
      z.focus();
      z.setSelectionRange(deb, fin);
      inserer(z, nouv);
      z.setSelectionRange(deb, deb + nouv.length);
    }

    deplacer(delta) {
      const z = this.zone;
      const p = Math.max(0, Math.min(z.value.length, z.selectionStart + delta));
      z.focus();
      z.setSelectionRange(p, p);
    }

    nouvelleLigne() {
      const z = this.zone, v = z.value, pos = z.selectionStart;
      const deb = debutLigne(v, pos);
      const ligne = v.slice(deb, pos);
      let indent = (ligne.match(/^[ \t]*/) || [''])[0];
      const avant = ligne.trimEnd();
      if (avant.endsWith('{') || avant.endsWith('(')) indent += INDENT;
      const apres = v.slice(z.selectionEnd);
      if ((avant.endsWith('{') && apres.trimStart().startsWith('}') && /^[ \t]*\}/.test(apres))) {
        const base = indent.slice(INDENT.length);
        inserer(z, '\n' + indent + '\n' + base);
        const p = z.selectionStart - base.length - 1;
        z.setSelectionRange(p, p);
        return;
      }
      inserer(z, '\n' + indent);
    }

    accoladeFermante() {
      const z = this.zone, v = z.value, pos = z.selectionStart;
      const deb = debutLigne(v, pos);
      const ligne = v.slice(deb, pos);
      if (/^[ \t]+$/.test(ligne) && z.selectionStart === z.selectionEnd) {
        const retire = Math.min(INDENT.length, ligne.length);
        z.setSelectionRange(pos - retire, pos);
        inserer(z, '}');
        return true;
      }
      return false;
    }

    touche(e) {
      if (this.zone.readOnly) return;
      if (e.key === 'Enter' && !e.shiftKey && !e.altKey && !e.metaKey && !e.ctrlKey && !e.isComposing) {
        e.preventDefault();
        this.nouvelleLigne();
      } else if (e.key === 'Tab') {
        e.preventDefault();
        inserer(this.zone, INDENT);
      } else if (e.key === '}' && !e.isComposing) {
        if (this.accoladeFermante()) e.preventDefault();
      }
    }

    avantSaisie(e) {
      if (this.zone.readOnly || this._dansSaisie || this.zone._interne) return;
      if (e.inputType === 'insertText' && e.data === '}') {
        this._dansSaisie = true;
        try { if (this.accoladeFermante()) e.preventDefault(); } finally { this._dansSaisie = false; }
      } else if (e.inputType === 'insertLineBreak' || e.inputType === 'insertParagraph') {
        // iOS : Entrée arrive parfois sans keydown exploitable
        e.preventDefault();
        this._dansSaisie = true;
        try { this.nouvelleLigne(); } finally { this._dansSaisie = false; }
      }
    }
  }

  /* ---------------- Barre de symboles au-dessus du clavier ---------------- */
  const SYMBOLES = [
    ['⇥', '\t', 'Tabulation'], ['//', 'C', 'Commenter ou décommenter la ligne (ou la sélection)'], ['{', '{'], ['}', '}'], ['(', '('], [')', ')'], [';', ';'], ['"', '"'], ['.', '.'],
    ['=', '='], ['<', '<'], ['>', '>'], ['+', '+'], ['-', '-'], ['*', '*'], ['/', '/'], ['[', '['], [']', ']'],
    ['!', '!'], ['&', '&'], ['|', '|'], ["'", "'"], ['_', '_'], ['%', '%'], [',', ','], [':', ':'], ['?', '?'],
    ['◀', 'G', 'Curseur à gauche'], ['▶', 'D', 'Curseur à droite'],
  ];

  const BarreSymboles = {
    el: null,
    editeur: null,
    minuteur: null,
    init() {
      this.el = document.getElementById('barreSymboles');
      for (const [aff, val, nom] of SYMBOLES) {
        const b = document.createElement('button');
        b.type = 'button';
        b.textContent = aff;
        b.setAttribute('aria-label', nom || ('Insérer ' + aff));
        b.dataset.val = val;
        this.el.appendChild(b);
      }
      const garder = (e) => { e.preventDefault(); };
      this.el.addEventListener('mousedown', garder);
      this.el.addEventListener('pointerdown', garder);
      let tap = null;
      this.el.addEventListener('touchstart', (e) => {
        const b = e.target.closest('button');
        tap = b ? { b, x: e.touches[0].clientX, y: e.touches[0].clientY, defile: false } : null;
      }, { passive: true });
      this.el.addEventListener('touchmove', (e) => {
        if (tap && Math.abs(e.touches[0].clientX - tap.x) > 8) tap.defile = true;
      }, { passive: true });
      this.el.addEventListener('touchend', (e) => {
        if (tap && !tap.defile) { e.preventDefault(); this.appuyer(tap.b); }
        tap = null;
      }, { passive: false });
      this.el.addEventListener('click', (e) => {
        const b = e.target.closest('button');
        if (b) this.appuyer(b);
      });
      if (window.visualViewport) {
        const placer = () => this.placer();
        visualViewport.addEventListener('resize', placer);
        visualViewport.addEventListener('scroll', placer);
      }
    },
    appuyer(b) {
      const ed = this.editeur;
      if (!ed) return;
      const v = b.dataset.val;
      if (v === 'C') ed.commenter();
      else if (v === 'G') ed.deplacer(-1);
      else if (v === 'D') ed.deplacer(1);
      else if (v === '}') { if (!ed.accoladeFermante()) ed.inserer('}'); }
      else ed.inserer(v);
    },
    attacher(ed) {
      if (ed.zone.readOnly) return;
      clearTimeout(this.minuteur);
      this.editeur = ed;
      this.el.hidden = false;
      document.body.classList.add('clavier');
      this.placer();
    },
    detacher(ed) {
      this.minuteur = setTimeout(() => {
        if (this.editeur === ed && document.activeElement !== ed.zone) {
          this.el.hidden = true;
          this.editeur = null;
          document.body.classList.remove('clavier');
        }
      }, 150);
    },
    placer() {
      if (!this.el || this.el.hidden) return;
      const vv = window.visualViewport;
      if (!vv) { this.el.style.bottom = '0px'; return; }
      const bas = Math.max(0, window.innerHeight - (vv.height + vv.offsetTop));
      this.el.style.bottom = bas + 'px';
    },
  };

  Editeur.tous = new Set();
  Editeur.reajuster = function () {
    for (const ed of Editeur.tous) {
      if (!document.body.contains(ed.racine)) { Editeur.tous.delete(ed); continue; }
      ed.zone.setAttribute('wrap', document.body.classList.contains('retour-ligne') ? 'soft' : 'off');
      ed.majGouttiere();
      ed.ajuster();
    }
  };

  window.Editeur = Editeur;
  window.BarreSymboles = BarreSymboles;
})();
