# Derlenmiş uygulamayı (kaynak/metronom.html) kurulabilir web uygulamasına çevirir:
#   python3 kaynak/pwa_yap.py   ->  index.html, manifest.webmanifest, sw.js
import re, json, os
SURUM = os.environ.get('SURUM', '69')
frag = open('kaynak/metronom.html', encoding='utf-8').read()
i = frag.index('</style>') + len('</style>')
bas, govde = frag[:i], frag[i:]
baslik = re.search(r'<title>.*?</title>', bas, re.S).group(0)
stil = re.search(r'<style>.*?</style>', bas, re.S).group(0)
html = f'''<!doctype html>
<html lang="tr">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<meta name="theme-color" content="#f6f6f2" media="(prefers-color-scheme: light)">
<meta name="theme-color" content="#151614" media="(prefers-color-scheme: dark)">
<meta name="color-scheme" content="light dark">
<meta name="mobile-web-app-capable" content="yes">
<meta name="apple-mobile-web-app-capable" content="yes">
<meta name="apple-mobile-web-app-title" content="Göz Metronomu">
<meta name="apple-mobile-web-app-status-bar-style" content="black-translucent">
<link rel="manifest" href="manifest.webmanifest">
<link rel="icon" type="image/png" sizes="32x32" href="simge/simge-32.png">
<link rel="apple-touch-icon" href="simge/simge-180.png">
{baslik}
<style>
  html {{ padding-top: env(safe-area-inset-top, 0px); padding-bottom: env(safe-area-inset-bottom, 0px); }}
  body {{ margin: 0; font: 14px system-ui, -apple-system, "Segoe UI", Roboto, sans-serif; }}
  [hidden] {{ display: none !important; }}
  img {{ max-width: 100%; }}
</style>
{stil}
</head>
<body>
{govde}
<script>
// Kurulabilir uygulama: çevrimdışı çalışma + egzersiz sırasında ekranın kararmasını engelleme
if ('serviceWorker' in navigator) {{
  window.addEventListener('load', () => {{ navigator.serviceWorker.register('sw.js').catch(() => {{}}); }});
}}
// Güncelleme: açılışta ve uygulamaya geri dönünce surum.json'a bakar; yeni sürüm varsa üstte şerit çıkar.
// Ana ekranın altında her zaman 'Sürüm N · Güncelle' düğmesi durur (önbelleği temizleyip yeniden yükler).
const UYG_SURUM = {SURUM};
(() => {{
  const egzersizde = () => !!document.querySelector('[id$="-calis"]:not(.hidden)') || (document.getElementById('rt-bar') && document.getElementById('rt-bar').classList.contains('on'));
  async function guncelle() {{
    const b = document.getElementById('gnc-serit-dugme'), a = document.getElementById('gnc-alt-dugme');
    [b, a].forEach(x => {{ if (x) {{ x.disabled = true; x.textContent = 'Güncelleniyor…'; }} }});
    // her adım en çok 3 sn bekler; takılırsa yine de yeniden yükler
    const git = () => location.replace(location.pathname + '?g=' + Date.now());
    const yedek = setTimeout(git, 6000);
    const sinirli = (p) => Promise.race([p, new Promise(r => setTimeout(r, 3000))]);
    // eski kayıtlı kopyayı tamamen kaldır: service worker kaydını sil + önbelleği boşalt (sayfa açılınca yeniden kaydolur)
    try {{ if (navigator.serviceWorker) {{ const rr = await sinirli(navigator.serviceWorker.getRegistrations()); if (rr) await sinirli(Promise.all(rr.map(x => x.unregister().catch(() => {{}})))); }} }} catch (e) {{}}
    try {{ if (window.caches) {{ const k = await sinirli(caches.keys()); if (k) await sinirli(Promise.all(k.map(x => caches.delete(x)))); }} }} catch (e) {{}}
    clearTimeout(yedek);
    git();
  }}
  // adres çubuğundaki ?g=... izini temizle
  if (/[?&]g=/.test(location.search)) {{ try {{ history.replaceState(null, '', location.pathname); }} catch (e) {{}} }}
  let yeni = 0;
  function serit() {{
    if (!yeni || egzersizde()) return;
    let d = document.getElementById('gnc-serit');
    if (!d) {{
      d = document.createElement('div');
      d.id = 'gnc-serit';
      d.style.cssText = 'position:fixed;left:0;right:0;top:0;z-index:99999;display:flex;align-items:center;justify-content:center;gap:12px;padding:calc(env(safe-area-inset-top,0px) + 10px) 14px 10px;background:#2e7d32;color:#fff;font:600 15px system-ui,sans-serif;box-shadow:0 2px 8px rgba(0,0,0,.3)';
      const y = document.createElement('span'); y.textContent = 'Yeni sürüm var (' + yeni + ')';
      const b = document.createElement('button'); b.id = 'gnc-serit-dugme'; b.textContent = 'Güncelle';
      b.style.cssText = 'background:#fff;color:#2e7d32;border:0;border-radius:8px;padding:8px 16px;font:700 15px system-ui,sans-serif';
      b.onclick = guncelle;
      d.appendChild(y); d.appendChild(b); document.body.appendChild(d);
    }}
  }}
  async function denetle() {{
    try {{
      const r = await fetch('surum.json?t=' + Date.now(), {{ cache: 'no-store' }});
      if (!r.ok) return;
      const j = await r.json();
      if (j && j.surum > UYG_SURUM) {{ yeni = j.surum; serit(); }}
    }} catch (e) {{}}
  }}
  function altDugme() {{
    const ana = document.getElementById('ekran-ana');
    if (!ana || document.getElementById('gnc-alt')) return;
    const d = document.createElement('div');
    d.id = 'gnc-alt';
    d.style.cssText = 'margin-top:18px;text-align:center;opacity:.75;font-size:13px';
    const y = document.createElement('span'); y.textContent = 'Sürüm ' + UYG_SURUM + ' · ';
    const b = document.createElement('button'); b.id = 'gnc-alt-dugme'; b.className = 'alt kucuk'; b.textContent = 'Güncelle';
    b.onclick = guncelle;
    d.appendChild(y); d.appendChild(b); ana.appendChild(d);
  }}
  window.addEventListener('load', () => {{ altDugme(); denetle(); }});
  document.addEventListener('visibilitychange', () => {{ if (document.visibilityState === 'visible') denetle(); }});
  setInterval(() => {{ if (yeni) serit(); else denetle(); }}, 10 * 60 * 1000);
  setInterval(serit, 3000);
}})();
(() => {{
  let kilit = null;
  const egzersizVar = () => !!document.querySelector('[id$="-calis"]:not(.hidden)') || (document.getElementById('rt-bar') && document.getElementById('rt-bar').classList.contains('on'));
  const al = async () => {{
    try {{ if (navigator.wakeLock && document.visibilityState === 'visible' && !kilit) {{ kilit = await navigator.wakeLock.request('screen'); kilit.addEventListener('release', () => {{ kilit = null; }}); }} }} catch (e) {{ kilit = null; }}
  }};
  const birak = () => {{ try {{ if (kilit) {{ kilit.release(); }} }} catch (e) {{}} kilit = null; }};
  setInterval(() => {{ if (egzersizVar()) al(); else birak(); }}, 2000);
  document.addEventListener('visibilitychange', () => {{ if (document.visibilityState === 'visible' && egzersizVar()) al(); }});
}})();
</script>
</body>
</html>
'''
open('index.html', 'w', encoding='utf-8').write(html)
json.dump({
  'id': './', 'name': 'Göz Takibi Metronomu', 'short_name': 'Göz Metronomu',
  'description': 'Hızlı okuma ve göz egzersizi uygulaması',
  'lang': 'tr', 'start_url': './', 'scope': './', 'display': 'standalone',
  'background_color': '#151614', 'theme_color': '#151614',
  'icons': [
    {'src': 'simge/simge-192.png', 'sizes': '192x192', 'type': 'image/png', 'purpose': 'any'},
    {'src': 'simge/simge-512.png', 'sizes': '512x512', 'type': 'image/png', 'purpose': 'any'},
    {'src': 'simge/simge-512.png', 'sizes': '512x512', 'type': 'image/png', 'purpose': 'maskable'}
  ]
}, open('manifest.webmanifest', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
sw = f'''// Çevrimiçiyken her zaman en yeni sürümü getirir, çevrimdışıyken kayıtlı kopyayı kullanır.
const ONBELLEK = 'goz-metronomu-v{SURUM}';
const DOSYALAR = ['./', 'index.html', 'manifest.webmanifest', 'simge/simge-192.png', 'simge/simge-512.png', 'simge/simge-180.png', 'simge/simge-32.png'];
self.addEventListener('install', e => {{
  e.waitUntil(caches.open(ONBELLEK).then(c => c.addAll(DOSYALAR)).then(() => self.skipWaiting()));
}});
self.addEventListener('activate', e => {{
  e.waitUntil(caches.keys().then(k => Promise.all(k.filter(x => x !== ONBELLEK).map(x => caches.delete(x)))).then(() => self.clients.claim()));
}});
self.addEventListener('fetch', e => {{
  if (e.request.method !== 'GET' || new URL(e.request.url).origin !== location.origin) return;
  e.respondWith(
    fetch(e.request.mode === 'navigate' ? new Request(e.request.url, {{ cache: 'no-cache' }}) : new Request(e.request, {{ cache: 'no-cache' }})).then(r => {{
      if (r && r.ok) {{ const kopya = r.clone(); caches.open(ONBELLEK).then(c => c.put(e.request, kopya)); }}
      return r;
    }}).catch(() => caches.match(e.request).then(r => r || caches.match('index.html')))
  );
}});
'''
open('sw.js', 'w', encoding='utf-8').write(sw)
json.dump({'surum': int(SURUM)}, open('surum.json', 'w', encoding='utf-8'))
print('PWA hazır, index.html', len(html) // 1024, 'KB')
