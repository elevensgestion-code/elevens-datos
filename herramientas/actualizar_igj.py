# Baja el último archivo de la IGJ (datos.jus.gob.ar) si cambió, y lo parte en pedazos de menos de 100 MB,
# que es el máximo que acepta GitHub por archivo. La aplicación baja los pedazos y los vuelve a unir.
# Deja «igj.json» con la lista de pedazos. Uso: python herramientas/actualizar_igj.py
import os, re, json, glob, time, urllib.request
API = 'https://datos.jus.gob.ar/api/3/action/package_show?id=entidades-constituidas-en-la-inspeccion-general-de-justicia-igj'
UA = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/131 Safari/537.36'}
PARTE = 95 * 1000 * 1000
def abrir(u, t=300):
    for i in range(4):
        try: return urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=t)
        except Exception as e:
            print('Reintento', i + 1, e, flush=True); time.sleep(10 * (i + 1))
    raise SystemExit('No se pudo conectar con ' + u)

recursos = json.load(abrir(API))['result']['resources']
def orden(r):
    m = re.search(r'igj-(\d{4})-(semestre|cuatrimestre)-(\d)\.zip$', r.get('url', ''))
    return (int(m[1]), int(m[3]) * (2 if m[2] == 'cuatrimestre' else 3)) if m else (0, 0)
ultimo = max(recursos, key=orden); url = ultimo['url']
antes = json.load(open('igj.json', encoding='utf-8')) if os.path.exists('igj.json') else {}
if antes.get('origen') == url and all(os.path.exists(p) for p in antes.get('partes', [])):
    print('La IGJ no cambió:', url); raise SystemExit(0)

print('Bajando', url, flush=True)
for p in glob.glob('IGJ.zip.*'): os.remove(p)
r = abrir(url); partes = []; total = 0; f = None
while True:
    b = r.read(1 << 20)
    if not b: break
    if f is None or f.tell() + len(b) > PARTE:
        if f: f.close()
        partes.append(f'IGJ.zip.{len(partes) + 1}'); f = open(partes[-1], 'wb')
    f.write(b); total += len(b)
if f: f.close()
if total < 50 * 1000 * 1000: raise SystemExit(f'El archivo bajado es demasiado chico ({total} bytes)')
json.dump({'origen': url, 'nombre': os.path.basename(url), 'bytes': total, 'partes': partes, 'fecha': time.strftime('%Y-%m-%d')},
          open('igj.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print(f'Listo: {os.path.basename(url)}, {total // 1000000} MB en {len(partes)} partes.')
