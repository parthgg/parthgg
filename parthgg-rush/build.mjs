// Joins the source files into one self-contained page: index.html
import fs from 'fs';
const at = f => new URL(f, import.meta.url), text = f => fs.readFileSync(at(f), 'utf8'), b64 = f => fs.readFileSync(at(f)).toString('base64');
const three = JSON.parse(text('package.json')).dependencies.three; // exact version, loaded from the jsDelivr CDN
const js = ['head', 'phys', 'world', 'maps', 'car', 'solid', 'motor', 'takedown', 'net', 'ui', 'race'].map(n => text(`src/${n}.js`)).join(''); // order matters: they share one scope
let page = text('src/shell.html');
for (const [k, v] of Object.entries({ F9: b64('fonts/unbounded-900.woff2'), F6: b64('fonts/unbounded-600.woff2'), V: three, JS: js, THUMBS: JSON.stringify([0, 1, 2, 3, 4, 5, 6, 7].map(i => 'data:image/jpeg;base64,' + b64(`thumbs/${i}.jpg`))) })) page = page.split(`%%${k}%%`).join(v);
fs.writeFileSync(at('index.html'), page);
console.log(`index.html: ${page.length} characters, three.js ${three}`);
