// Applique le garde-fou de js/java.js (boucles infinies) à des fichiers Java, hors navigateur.
// Usage : node tools/instrumenter.js < [{"nom":..., "code":...}]  ->  même liste, code instrumenté
const fs = require('fs');
const path = require('path');
const src = fs.readFileSync(path.join(__dirname, '..', 'js', 'java.js'), 'utf8');
const window = {};
const document = { addEventListener() {}, visibilityState: 'visible' };
new Function('window', 'document', 'performance', src)(window, document, { now: () => 0 });
const entree = JSON.parse(fs.readFileSync(0, 'utf8'));
process.stdout.write(JSON.stringify(entree.map((f) => ({ nom: f.nom, code: window.Java.instrumenter(f.code) }))));
