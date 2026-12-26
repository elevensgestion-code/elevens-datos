# Suma a «Sociedades Cordoba.zip» los avisos de las ediciones del Boletín Oficial de Córdoba (3ª sección)
# publicadas después de la última que tiene. Lo corre GitHub Actions de lunes a viernes; necesita pdftotext.
# Uso: python herramientas/actualizar_cordoba.py "Sociedades Cordoba.zip"
import sys, os, re, io, time, zipfile, datetime, subprocess, tempfile, urllib.request
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import boletin_cordoba as bc

ZIP = sys.argv[1]
UA = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/131 Safari/537.36'}
def get(u, t=120):
    for i in range(4):
        try: return urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=t).read()
        except Exception as e:
            if getattr(e, 'code', 0) == 404: return None
            time.sleep(5 * (i + 1))
    return None
def fecha_de(nombre):   # 3_Secc_DDMMAA o 3_Secc_DDMMAAAA -> AAAAMMDD
    m = re.search(r'3_Secc_-?(\d\d)(\d\d)(\d+)', nombre)
    if not m: return ''
    return m[3][:4] + m[2] + m[1] if len(m[3]) >= 4 and m[3][:2] == '20' and 2010 <= int(m[3][:4]) <= 2040 else '20' + m[3][:2] + m[2] + m[1]
limpio = lambda s: re.sub(r'[\t\n|;]+', ' ', s or '').strip()
clave = lambda n, fe: n if int(n) >= 100000 else n + '|' + fe[:4]

z = zipfile.ZipFile(ZIP); nombre = z.namelist()[0]
renglones = [l for l in z.read(nombre).decode('utf-8').split('\n')[1:] if l]
hasta = max(l[:8] for l in renglones)
vistos = {clave(l.split('\t')[1], l[:8]) for l in renglones}
print('El archivo llega hasta', hasta, '-', len(renglones), 'avisos', flush=True)

hoy = datetime.date.today(); d0 = datetime.date(int(hasta[:4]), int(hasta[4:6]), 1)
meses = []
while d0 <= hoy:
    meses.append(d0); d0 = (d0.replace(day=28) + datetime.timedelta(days=4)).replace(day=1)
nuevos = 0; tmp = tempfile.mkdtemp()
for mes in meses:
    h = get(f'https://boletinoficial.cba.gov.ar/{mes:%Y/%m}/')
    if not h: continue
    for u in sorted(set(re.findall(r'(https://boletinoficial\.cba\.gov\.ar/wp-content/[^"\'<> ]*/3_Secc_[^"\'/<> ]*\.pdf)', h.decode('utf-8', 'replace')))):
        fe = fecha_de(os.path.basename(u))
        if not fe or fe <= hasta: continue
        b = get(u)
        if not b: print('No se pudo bajar', u, flush=True); continue
        open(tmp + '/e.pdf', 'wb').write(b); subprocess.run(['pdftotext', '-enc', 'UTF-8', tmp + '/e.pdf', tmp + '/e.txt'], check=True)
        url = u.split('/wp-content/', 1)[1]; n0 = nuevos
        for a in bc.avisos(open(tmp + '/e.txt', encoding='utf-8', errors='replace').read(), fecha=fe):
            k = clave(a['n'], fe)
            if k in vistos: continue          # el mismo aviso se publica varios días: queda el primero
            vistos.add(k); nuevos += 1
            ps = ';'.join(f"{limpio(p[0])}|{p[1]}|{limpio(p[2])}|{p[3] if len(p) > 3 else ''}" for p in a['p'])
            renglones.append('\t'.join([fe, a['n'], limpio(a['s']), limpio(a['l']), a['c'], a['t'], url, ps, limpio(a.get('x', ''))]))
        print(os.path.basename(u), fe, nuevos - n0, 'avisos nuevos', flush=True); time.sleep(.5)

if not nuevos: print('No hay ediciones nuevas.'); sys.exit(0)
renglones.sort(key=lambda l: (l[:8], l.split('\t')[1]))
desde, hasta = renglones[0][:8], renglones[-1][:8]
with zipfile.ZipFile(ZIP, 'w', zipfile.ZIP_DEFLATED, compresslevel=9) as z:
    z.writestr(f'cordoba-{hasta}.tsv', f'#{desde}\t{hasta}\t{len(renglones)}\n' + '\n'.join(renglones) + '\n')
print(f'Listo: {nuevos} avisos nuevos; {len(renglones)} en total, del {desde} al {hasta}.')
