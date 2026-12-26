# Baja la lista de facturas apócrifas de ARCA y la guarda como «Facturas apocrifas.zip» si es más nueva.
# Uso: python herramientas/actualizar_apocrifas.py
import os, re, io, time, zipfile, urllib.request
URL = 'https://servicioscf.afip.gob.ar/Facturacion/facturasapocrifas/DownloadFile.aspx'
UA = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/131 Safari/537.36'}
SALIDA = 'Facturas apocrifas.zip'
def fecha(datos):   # «Generado - DD/MM/AAAA» dentro del .txt -> AAAAMMDD
    z = zipfile.ZipFile(io.BytesIO(datos)); n = [x for x in z.namelist() if x.lower().endswith('.txt')][0]
    t = z.read(n).decode('latin-1'); m = re.search(r'Generado\s*-\s*(\d\d)/(\d\d)/(\d{4})', t)
    if not m or t.count('\n') < 1000: raise SystemExit('La lista bajada no tiene el formato esperado')
    return m[3] + m[2] + m[1]
for i in range(4):
    try: datos = urllib.request.urlopen(urllib.request.Request(URL, headers=UA), timeout=120).read(); break
    except Exception as e: print('Reintento', i + 1, e, flush=True); time.sleep(10 * (i + 1))
else: raise SystemExit('No se pudo bajar la lista de ARCA')
nueva = fecha(datos); vieja = fecha(open(SALIDA, 'rb').read()) if os.path.exists(SALIDA) else ''
if nueva <= vieja: print('Sin cambios: la lista es del', vieja); raise SystemExit(0)
open(SALIDA, 'wb').write(datos)
print('Lista actualizada al', nueva)
