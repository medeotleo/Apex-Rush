// Estrae da radio.js i testi inglesi/italiani (LINES) e da game.js i motivi di penalità: input di build_pack.py
const fs = require('fs'), path = require('path'), root = path.join(__dirname, '..', '..');
const r = fs.readFileSync(path.join(root, 'radio.js'), 'utf8');
const a = r.indexOf('const LINES = {'), b = r.indexOf('const fill =');
const LINES = new Function(r.slice(a, b).replace('const LINES =', 'return').replace(/;\s*$/, ''))();
fs.writeFileSync(path.join(__dirname, 'lines.json'), JSON.stringify(LINES, null, 1));
const g = fs.readFileSync(path.join(root, 'game.js'), 'utf8');
const c = g.indexOf('const PEN_WHY = {'), d = g.indexOf('};', c) + 2;
const PEN_WHY = new Function(g.slice(c, d).replace('const PEN_WHY =', 'return').replace(/;\s*$/, ''))();
fs.writeFileSync(path.join(__dirname, 'data.json'), JSON.stringify({ PEN_WHY }, null, 1));
console.log(Object.keys(LINES.en).length, 'chiavi,', Object.keys(PEN_WHY).length, 'motivi');
