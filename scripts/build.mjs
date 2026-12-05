// www/ klasörünü üretir: sayfa, ders paketleri, gömülü yazı tipleri ve yerel köprü paketi.
import { build } from 'esbuild';
import fs from 'node:fs';
import path from 'node:path';

const root = path.resolve(path.dirname(new URL(import.meta.url).pathname), '..');
const www = path.join(root, 'www');
fs.rmSync(www, { recursive: true, force: true });
fs.mkdirSync(path.join(www, 'fonts'), { recursive: true });

fs.copyFileSync(path.join(root, 'src/index.html'), path.join(www, 'index.html'));

// Dersler: src/dersler/<kod>.json ({meta, q}) → www/ders/<kod>.json + www/dersler.json (liste)
// Baştan anlatımlar: src/basit/<kod>.json ({a: {içerik özeti: [anlatım, akılda tut]}}) → www/basit/<kod>.json;
// yalnız bugünkü soruların özetiyle eşleşenler alınır (soru değiştiyse eski anlatımı gösterilmez).
fs.mkdirSync(path.join(www, 'ders'), { recursive: true });
fs.mkdirSync(path.join(www, 'basit'), { recursive: true });
const liste = [];
for (const f of fs.readdirSync(path.join(root, 'src/dersler')).filter(f => f.endsWith('.json'))) {
  const paket = JSON.parse(fs.readFileSync(path.join(root, 'src/dersler', f), 'utf8'));
  const { meta, q } = paket;
  if (!meta || !Array.isArray(q) || q.length !== meta.soru) throw new Error(`${f}: soru sayısı meta ile uyuşmuyor`);
  if (q.some(x => !x.h)) throw new Error(`${f}: içerik özeti (h) eksik; python3 tools/smmm/duzen.py ${meta.kod} çalıştırın`);
  fs.writeFileSync(path.join(www, 'ders', `${meta.kod}.json`), JSON.stringify(paket));
  let basit = 0;
  const bKaynak = path.join(root, 'src/basit', `${meta.kod}.json`);
  if (fs.existsSync(bKaynak)) {
    const hs = new Set(q.map(x => x.h));
    const a = {};
    for (const [h, v] of Object.entries(JSON.parse(fs.readFileSync(bKaynak, 'utf8')).a || {})) {
      if (hs.has(h) && Array.isArray(v) && v.length === 2) { a[h] = v; basit++; }
    }
    if (basit) fs.writeFileSync(path.join(www, 'basit', `${meta.kod}.json`), JSON.stringify({ a }));
  }
  liste.push({ kod: meta.kod, ad: meta.ad, kisa: meta.kisa, soru: meta.soru, deneme: meta.deneme, konuTest: meta.konuTest, denemeSay: meta.denemeSay, sira_no: meta.sira_no, mevzuat: meta.mevzuat, basit, bolum: meta.bolum, sinav: meta.sinav, genel: !!meta.genel, sure: meta.sure, toplam: meta.toplam, eksik: meta.eksik });
}
liste.sort((a, b) => a.sira_no - b.sira_no);
fs.writeFileSync(path.join(www, 'dersler.json'), JSON.stringify(liste));
console.log('dersler:', liste.map(d => `${d.kod} (${d.soru})`).join(', '));
console.log('baştan anlatım:', liste.map(d => `${d.kod} ${d.basit}`).join(', '));

// Yazı tipleri: yalnızca latin ve latin-ext (Türkçe karakterler) alt kümeleri, woff2
const fontlar = [
  ['@fontsource/barlow-condensed', ['600', '700']],
  ['@fontsource/source-sans-3', ['400', '600', '700']],
];
let css = '';
for (const [paket, agirliklar] of fontlar) {
  const dir = path.join(root, 'node_modules', paket);
  for (const w of agirliklar) {
    const metin = fs.readFileSync(path.join(dir, `${w}.css`), 'utf8');
    for (const blok of metin.split('@font-face').slice(1)) {
      const m = /url\(\.\/files\/([^)]+?-latin(?:-ext)?-\d+-normal\.woff2)\)/.exec(blok);
      if (!m) continue;
      fs.copyFileSync(path.join(dir, 'files', m[1]), path.join(www, 'fonts', m[1]));
      const temiz = blok
        .replace(/src:[^;]+;/, `src: url(${m[1]}) format('woff2');`)
        .replace(/\/\*[^*]*\*\//g, '');
      css += '@font-face' + temiz.trimEnd() + '\n';
    }
  }
}
fs.writeFileSync(path.join(www, 'fonts', 'fonts.css'), css);

await build({
  entryPoints: [path.join(root, 'src/native.js')],
  bundle: true,
  minify: true,
  format: 'iife',
  target: ['safari15', 'chrome90'],
  outfile: path.join(www, 'native.js'),
  logLevel: 'warning',
});

// Web sürümü (PWA): manifest, simgeler ve çevrimdışı önbellek. Yerel uygulamada service worker kaydedilmez.
fs.mkdirSync(path.join(www, 'icons'), { recursive: true });
for (const f of fs.readdirSync(path.join(root, 'web/icons'))) fs.copyFileSync(path.join(root, 'web/icons', f), path.join(www, 'icons', f));
fs.copyFileSync(path.join(root, 'web/manifest.json'), path.join(www, 'manifest.webmanifest'));
{
  const { createHash } = await import('node:crypto');
  const liste = (d, on = '') => fs.readdirSync(d, { withFileTypes: true }).flatMap(f =>
    f.isDirectory() ? liste(path.join(d, f.name), on + f.name + '/') : [on + f.name]);
  const tum = liste(www).filter(f => f !== 'sw.js').sort();
  const ozet = createHash('sha1');
  for (const f of tum) ozet.update(f).update(fs.readFileSync(path.join(www, f)));
  // Uygulama kabuğu kurulumda önbelleğe alınır; ders ve anlatım dosyaları ilk açılışta (sonra internetsiz çalışır)
  const kabuk = ['./', ...tum.filter(f => !/^(ders|basit)\//.test(f))];
  const surum = ozet.digest('hex').slice(0, 12);
  fs.writeFileSync(path.join(www, 'sw.js'), `const ONBELLEK = 'uygulama-${surum}';
const KABUK = ${JSON.stringify(kabuk)};
self.addEventListener('install', e => e.waitUntil(caches.open(ONBELLEK).then(c => c.addAll(KABUK)).then(() => self.skipWaiting())));
self.addEventListener('activate', e => e.waitUntil(caches.keys().then(ks => Promise.all(ks.filter(k => k !== ONBELLEK).map(k => caches.delete(k)))).then(() => self.clients.claim())));
self.addEventListener('fetch', e => {
  if (e.request.method !== 'GET' || new URL(e.request.url).origin !== location.origin) return;
  e.respondWith(caches.open(ONBELLEK).then(c => c.match(e.request, { ignoreSearch: true }).then(r => r || fetch(e.request).then(y => { if (y.ok) c.put(e.request, y.clone()); return y; }))));
});
`);
  console.log(`web: manifest, ${fs.readdirSync(path.join(root, 'web/icons')).length} simge, service worker (${kabuk.length} kabuk dosyası, sürüm ${surum})`);
}

const boyut = d => fs.readdirSync(d, { withFileTypes: true }).reduce((t, f) =>
  t + (f.isDirectory() ? boyut(path.join(d, f.name)) : fs.statSync(path.join(d, f.name)).size), 0);
console.log(`www hazır: ${(boyut(www) / 1024).toFixed(0)} KB`);
