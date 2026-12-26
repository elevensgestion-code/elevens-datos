# Extrae de la 3ª sección del Boletín Oficial de Córdoba (texto) los avisos de sociedades
# con las personas que figuran (nombre, DNI, cargo).
import re, unicodedata
FORMAS = r'S\.?\s?R\.?\s?L\.?|S\.?\s?A\.?\s?S\.?|S\.?\s?A\.?(?:\s?[ICFAGM]\.?){0,4}|SOCIEDAD AN[OÓ]NIMA|SOCIEDAD DE RESPONSABILIDAD LIMITADA|SOCIEDAD POR ACCIONES SIMPLIFICADA|S\.?\s?C\.?\s?A\.?|S\.?\s?C\.?\s?S\.?|SOCIEDAD COLECTIVA|SOCIEDAD EN COMANDITA|S\.?\s?DE\s?H\.?|SOCIEDAD DE HECHO|SOCIEDAD SIMPLE'
RE_FORMA = re.compile(r'(?:^|[\s,.])(' + FORMAS + r')(?=$|[\s,.;)–-])', re.I)
CAB = re.compile(r'^(?:(?:LUNES|MARTES|MI[EÉ]RCOLES|JUEVES|VIERNES|S[AÁ]BADO|DOMINGO) \d{1,2} DE [A-ZÁÉÍÓÚ]+ DE \d{4}|https?://boletinoficial|AÑO [CXLVI]+ - TOMO|BOLET[IÍ]N OFICIAL\s*-\s*AÑO|CÓRDOBA, \d{1,2} DE|BOLET[IÍ]N OFICIAL DE LA PROVINCIA|\d{4} - A[ñn]o d|\d+\s*$|[0-9]ª?\s*SECCI[OÓ]N|SOCIEDADES COMERCIALES\s*$|ASAMBLEAS\s*$|SECCI[OÓ]N\s)', re.I)
PIE = re.compile(r'\n\s*(?:\d+\s+d[ií]as?\s*-\s*)?N[º°o.]*\s*:?\s*(\d{4,7})\s*-\s*[^\n]{0,40}?-\s*(\d{1,2}/\d{1,2}/\d{2,4})\s*-\s*BOE\s*(?=\n)')
PIE_SOC = re.compile(r'\n\s*N[º°o]\s*:?\s*(\d{3,7})\s*[-–]\s*(?:\$\s*[\d.,]*[-.]*|s/?c\.?-?)\s*(?=\n)', re.I)
PIE_VIEJO = re.compile(r'\n\s*\d+\s+d[ií]as?\s*[-–]\s*(?:N[º°o.]*\s*:?\s*)?(\d{3,7})\s*[-–]\s*(\d{1,2}/\d{1,2}/\d{2,4})\s*(?:[-–]\s*(?:\$\s*[\d.,]*[-.]*|s/?c\.?-?)\s*)?(?=\n)', re.I)
DNI = re.compile(r'(?:D\.?\s?N\.?\s?I\.?|Documento Nacional de Identidad|L\.?\s?E\.?|L\.?\s?C\.?)\s*(?:N[º°o.]*\s*)?[:.]?\s*((?:\d{1,2}[.\s]?)?\d{3}[.\s]?\d{3})\b', re.I)
CUIL = re.compile(r'C\.?\s?U\.?\s?I\.?\s?[TL]\.?(?:\s?/\s?C\.?\s?U\.?\s?I\.?\s?[TL]\.?)?[^0-9]{0,14}(2[0347])[-\s.]?(\d{8})[-\s.]?(\d)\b', re.I)
CUIT = re.compile(r'C\.?\s?U\.?\s?I\.?\s?T\.?[^0-9]{0,14}(3[034])[-\s.]?(\d{8})[-\s.]?(\d)\b', re.I)
D_ = r'director(?:es|a|as)?'
CARGOS = [(r'vice\s?presidente(?:s|a)?', 'Vicepresidente'), (r'presidente(?:s|a)?', 'Presidente'),
          (D_ + r' titular(?:es)?', 'Director titular'), (D_ + r' suplente(?:s)?', 'Director suplente'), (D_, 'Director'),
          (r's[ií]ndic(?:o|a|os|as) titular(?:es)?', 'Síndico titular'), (r's[ií]ndic(?:o|a|os|as) suplente(?:s)?', 'Síndico suplente'), (r's[ií]ndic(?:o|a|os|as)', 'Síndico'),
          (r'soci(?:o|a|os|as) gerente(?:s)?', 'Socio gerente'), (r'gerente(?:s)?(?: titular(?:es)?)?', 'Gerente'), (r'gerente(?:s)? suplente(?:s)?', 'Gerente suplente'),
          (r'administrador(?:a|es|as)? titular(?:es)?', 'Administrador titular'), (r'administrador(?:a|es|as)? suplente(?:s)?', 'Administrador suplente'), (r'administrador(?:a|es|as)?', 'Administrador'),
          (r'representante(?:s)? legal(?:es)?', 'Representante legal'), (r'representaci[oó]n', 'Representante legal'), (r'liquidador(?:a|es|as)?', 'Liquidador'),
          (r'cedente(?:s)?', 'Cedente'), (r'cedi[oó]|ceden|cedieron', 'Cedente'), (r'cesionari(?:o|a|os|as)', 'Cesionario'), (r'accionista(?:s)?', 'Accionista'), (r'soci(?:o|a|os|as):', 'Socio'), (r'soci(?:o|a|os|as)', 'Socio')]
RE_CARGO = re.compile(r'\b(' + '|'.join(c for c, _ in sorted(CARGOS, key=lambda x: -len(x[0]))) + r')(?![a-záéíóúñ])', re.I)
def cargo(txt):
    for c, n in CARGOS:
        if re.fullmatch(c, txt, re.I): return n
TIPOS = [('constituci[oó]n', 'Constitución'), ('cesi[oó]n|cedi[oó]|cedieron|transferencia de (?:cuotas|acciones)', 'Cesión'),
         ('elecci[oó]n de (?:directores|directorio|gerentes?|administrador(?:es)?|autoridades)|designaci[oó]n de directores|designaci[oó]n de (?:autoridades|directorio|gerente|administrador)|renovaci[oó]n de (?:autoridades|directorio|gerencia)|elecci[oó]n de directorio', 'Autoridades'),
         ('renuncia', 'Renuncia'), ('disoluci[oó]n|liquidaci[oó]n', 'Disolución'), ('reforma|modificaci[oó]n|aumento de capital|cambio de (?:sede|domicilio)|transformaci[oó]n|fusi[oó]n|escisi[oó]n', 'Modificación'),
         ('convocatoria|convoca', 'Convocatoria')]
NOMBRE = re.compile(r"((?:[A-ZÁÉÍÓÚÑÜ][A-Za-zÁÉÍÓÚÑÜáéíóúñü'´`-]+|de|del|la|las|los|y|De|Del|La)(?:[ ,]+(?:[A-ZÁÉÍÓÚÑÜ][A-Za-zÁÉÍÓÚÑÜáéíóúñü'´`-]+|de|del|la|las|los|De|Del|La)){1,7})\s*[,(]?\s*(?:argentin[oa],?\s*)?(?:de nacionalidad \w+,?\s*)?(?:titular del|con|quien acredita identidad con|portador(?:a)? del|identificad[oa] con|mayor de edad,?)?\s*$")
NO_NOMBRE = set('DIRECTORES DIRECTORAS TITULARES SUPLENTES GERENTES ADMINISTRADORES ADMINISTRADORAS SINDICOS SÍNDICOS ACCIONISTAS CEDENTES CESIONARIOS PRESIDENTA VICEPRESIDENTA SOCIAS INTEGRANTES MIEMBROS DNI D.N.I SR SRA SRES SEÑOR SEÑORA SEÑORES DON DOÑA EL LA LOS LAS DE DEL Y E SOCIOS SOCIO SOCIA PRESIDENTE VICEPRESIDENTE DIRECTOR DIRECTORA TITULAR SUPLENTE GERENTE ADMINISTRADOR ADMINISTRADORA SINDICO SÍNDICO ACCIONISTA CEDENTE CESIONARIO ARGENTINO ARGENTINA CUIT CUIL N NRO NUM'.split())
def nombre(antes):
    antes = re.sub(r'\s+', ' ', antes[-110:])
    antes = re.split(r'[;:)\]•]|\d\)|\b(?:y|e)\s(?=[A-ZÁÉÍÓÚÑ])|\b(?:Sr|Sra|Sres|Srta|Dr|Dra|Cr|Cra|Ing|Lic|Arq)\.\s*|\b(?:señor(?:a)?|don|doña)\s', antes)[-1]
    antes = re.sub(r'\s*\((?:[^)]*)$', '', antes)
    # Quita lo que va entre el nombre y el DNI: «argentino, casado, mayor de edad, comerciante,»
    partes = antes.split(',')
    while len(partes) > 1 and (not partes[-1].strip() or re.match(r'\s*(?:argentin|extranjer|uruguay|paraguay|bolivian|peruan|chilen|brasile|italian|español|casad|solter|divorciad|viud|separad|mayor de edad|de profesi|profesi|comerciante|empresari|productor|ingenier|abogad|contador|m[eé]dic|docente|jubilad|ama de casa|estudiante|nacid|de nacionalidad|nacionalidad|con domicilio|domiciliad|estado civil|sexo|de \d+ años|\d|\(|DNI|D\.N)', partes[-1], re.I)): partes.pop()
    antes = ','.join(partes)
    m = NOMBRE.search(antes)
    if not m: return None
    w = [x for x in re.split(r'[ ,]+', m[1]) if x]
    while w and (w[0].upper().strip('.:') in NO_NOMBRE or w[0].lower() in ('de', 'del', 'la', 'las', 'los', 'y')): w.pop(0)
    while w and (w[-1].upper().strip('.') in NO_NOMBRE or w[-1].lower() in ('de', 'del', 'la', 'las', 'los', 'y')): w.pop()
    if not 2 <= len(w) <= 7 or any(x.upper() in ('SOCIEDAD', 'CORDOBA', 'CÓRDOBA', 'PROVINCIA', 'REPUBLICA', 'REPÚBLICA', 'CIUDAD', 'BARRIO', 'CALLE') for x in w): return None
    return ' '.join(w)
def final(menciones):
    # Si renunció y después lo designaron de nuevo, vale lo último; ser socio no se pierde por renunciar a un cargo
    if 'Renuncia' not in menciones: return set(menciones)
    k = len(menciones) - 1 - menciones[::-1].index('Renuncia')
    despues = set(menciones[k + 1:]) - {'Renuncia'}
    return despues | ({'Socio'} & set(menciones)) if despues else {'Renuncia'} | ({'Socio'} & set(menciones))
def resumen(c, n=260):
    c = re.sub(r'\s+', ' ', c).strip()
    return c if len(c) <= n else c[:n].rsplit(' ', 1)[0] + '…'
def sa(s): return unicodedata.normalize('NFD', s).encode('ascii', 'ignore').decode().upper()
def tipo(txt):
    c = txt[:600]
    for r, n in TIPOS:
        if re.search(r, c, re.I): return n
    return 'Otro'
def avisos(texto, archivo='', fecha=''):
    lineas = [l for l in texto.replace('\f', '\n').split('\n') if not CAB.match(l.strip())]
    t = '\n' + '\n'.join(lineas)
    # Hasta 2015 el pie era «5 días - 8006 - 8/5/2013 - $ 530.-» (sin «Nº» ni «BOE»): se lo lleva al formato actual
    t = PIE_VIEJO.sub(lambda m: f'\n1 día - Nº {m[1]} - $ - {m[2]} - BOE', t)
    # y en los avisos de sociedades «N° 7957 - $ 140.-», sin fecha: vale la de la edición (AAAAMMDD)
    if fecha: t = PIE_SOC.sub(lambda m: f'\n1 día - Nº {m[1]} - $ - {int(fecha[6:])}/{int(fecha[4:6])}/{fecha[:4]} - BOE', t)
    partes = PIE.split(t); out = []
    # partes: [aviso, numero, fecha, aviso, numero, fecha, ..., resto]
    for i in range(0, len(partes) - 2, 3):
        a, num, fecha = partes[i], partes[i + 1], partes[i + 2]
        r = aviso(a.strip())
        if r: d_, m_, a_ = fecha.split('/'); r['n'] = num; r['f'] = f"{a_ if len(a_) == 4 else '20' + a_}{int(m_):02d}{int(d_):02d}"; out.append(r)
    return out
def aviso(a):
    ls = [l.strip() for l in a.split('\n')]
    while ls and not ls[0]: ls.pop(0)
    tit = []
    for l in ls[:5]:
        if l and l == l.upper() and re.search(r'[A-ZÑ]{2}', l) and len(l) < 90: tit.append(l)
        else: break
    if not tit: return None
    cuerpo = re.sub(r'(\w)-\s*\n\s*(\w)', r'\1\2', '\n'.join(ls[len(tit):])); cuerpo = re.sub(r'\s+', ' ', cuerpo)
    cands = [' '.join(tit[:k]) for k in range(len(tit), 0, -1)]
    cs = sa(cuerpo); nom = next((c for c in cands if sa(c).replace('.', '') in cs.replace('.', '')), None)
    if not nom: nom = cands[-1] if len(tit) > 1 and not RE_FORMA.search(tit[-1]) and len(tit[-1].split()) <= 4 else cands[0]
    loc0 = ''
    if sa(nom).replace('.', '') not in cs.replace('.', ''):
        # La localidad a veces va delante del nombre en el mismo renglón: «ARROYITO EL LALO S.A.»
        w = nom.split()
        for k in (1, 2, 3):
            r = ' '.join(w[k:])
            if len(w) - k >= 2 and RE_FORMA.search(r) and sa(r).replace('.', '') in cs.replace('.', ''): nom, loc0 = r, ' '.join(w[:k]); break
    if not RE_FORMA.search(nom): return None
    nom = re.sub(r'\s+', ' ', nom).strip(' .-–')
    # Lo que sigue al tipo de sociedad en el título es la localidad o el tipo de aviso: «ROCALE S.A. VILLA CARLOS PAZ RENUNCIA…»
    mf = list(RE_FORMA.finditer(nom)); en_titulo = ''
    if mf and nom[mf[-1].end():].strip(' .-–') and not re.match(r'\s*(?:Y\s|E\s|&)', nom[mf[-1].end():]):
        resto = nom[mf[-1].end():].strip(' .-–'); nom = nom[:mf[-1].end()].strip(' .-–')
        en_titulo = resto
        if not loc0: loc0 = re.split(r'(?:^|\s+)(?:RENUNCIA|ELECCI[OÓ]N|DESIGNACI[OÓ]N|CONSTITUCI[OÓ]N|CESI[OÓ]N|MODIFICACI[OÓ]N|REFORMA|AUMENTO|DISOLUCI[OÓ]N|ACTA|EDICTO|AVISO|INSCRIPCI[OÓ]N|CAMBIO|RECTIFICA|AMPLIA|FE DE ERRATAS)\b', resto, flags=re.I)[0].strip(' .-–') if len(resto.split()) <= 8 else ''
    loc = loc0 or tit[-1] if loc0 or len(tit) > 1 and not RE_FORMA.search(tit[-1]) and sa(tit[-1]) not in sa(nom) and len(tit[-1].split()) <= 5 else ''
    if re.match(r'(?:RENUNCIA|ELECCI[OÓ]N|DESIGNACI[OÓ]N|CONSTITUCI[OÓ]N|CESI[OÓ]N|MODIFICACI[OÓ]N|REFORMA|AUMENTO|DISOLUCI[OÓ]N|ACTA|EDICTO|AVISO|INSCRIPCI[OÓ]N|CAMBIO|RECTIFICA|AMPLIA|FE DE ERRATAS|PRESCINDENCIA|NOMBRAMIENTO|REGULARIZACI[OÓ]N|SUBSANACI[OÓ]N|TRANSFORMACI[OÓ]N|FUSI[OÓ]N|ESCISI[OÓ]N|LIQUIDACI[OÓ]N|CONVOCATORIA)\b', loc, re.I):
        en_titulo += ' ' + loc; loc = ''
    if not re.search(r'[A-Za-zÁÉÍÓÚÑáéíóúñ]{3}', loc) or loc.upper() in ('UTE', 'U.T.E', 'SRL', 'SA', 'SAS'): loc = ''
    tp = tipo(en_titulo + ' ' + cuerpo)
    if tp == 'Convocatoria': return None
    cuit = ''
    m = CUIT.search(cuerpo[:700])
    if m: cuit = m[1] + m[2] + m[3]
    ps = {}; ms = [m for m in DNI.finditer(cuerpo)]; previo = None   # (fin del DNI anterior, su cargo)
    for k, m in enumerate(ms):
        dni = re.sub(r'\D', '', m[1]).lstrip('0')
        if not 6 <= len(dni) <= 8: continue
        n = nombre(cuerpo[:m.start()])
        if not n: continue
        ini = cuerpo.rfind(n.split()[0], 0, m.start()); ini = ini if ini >= 0 else m.start()
        fin = ms[k + 1].start() if k + 1 < len(ms) else len(cuerpo)
        roles = []
        desp = cuerpo[m.end():min(fin, m.end() + 220)]
        mm = re.search(r'(?:en (?:el )?car[aá]cter de|como|cargo de|para el cargo de|\()\s*(?:\w+\s){0,2}?(' + RE_CARGO.pattern[3:-len('(?![a-záéíóúñ])')-1] + r')', desp, re.I)
        if mm: roles.append(cargo(mm[1]))
        hueco = cuerpo[previo[0]:ini] if previo and previo[0] <= ini else None
        if hueco is not None and len(hueco) < 160:
            ca = list(RE_CARGO.finditer(hueco))
            if ca: roles.append(cargo(ca[-1][1]))
            elif previo[1] and re.fullmatch(r'[\s,;.]*(?:y|e)?[\s,;.]*(?:(?:el|la) (?:señor|señora|sr\.|sra\.)\s*)?', hueco, re.I): roles.append(previo[1])
        else:
            ca = list(RE_CARGO.finditer(cuerpo[max(0, ini - 90):ini]))
            if ca: roles.append(cargo(ca[-1][1]))
        frase = re.split(r'[;:]|\(\w{1,4}\)', cuerpo[max(0, ini - 160):ini])[-1]
        if re.search(r'renuncias? (?:presentadas? |formuladas? |interpuestas? )?(?:de|del|por|efectuadas? por)\b|aceptar? (?:la|las) renuncias?|aceptaci[oó]n de (?:la|las) renuncias?|renunci[oó]|dimisi[oó]n de|\bcese (?:de|del)\b|remoci[oó]n de', frase, re.I) or re.match(r'[\s,.]*(?:quien|que)?\s*(?:present[oó] (?:su )?renuncia|renunci[oó])', desp, re.I):
            roles = ['Renuncia']
        elif not roles and hueco is not None and previo and previo[1] == 'Renuncia' and re.fullmatch(r'[\s,;.]*(?:y|e)?[\s,]*', hueco or ''): roles = ['Renuncia']
        if not roles and tp == 'Constitución': roles.append('Socio')
        # Quien suscribe o es titular de cuotas o acciones es socio
        if not any(roles) and tp != 'Cesión' and re.search(r'\b(?:cuotas|acciones)\b', cuerpo[m.end():min(fin, m.end() + 400)], re.I): roles.append('Socio')
        r = next((x for x in roles if x), '')
        previo = (m.end(), r)
        p = ps.setdefault(dni, [n, dni, [], ''])
        if r: p[2].append(r)
        # CUIT/CUIL de la persona, si va después del DNI (se comprueba que corresponda al mismo número)
        cu = CUIL.search(cuerpo[m.end():min(fin, m.end() + 140)])
        if cu and not p[3] and cu[2].lstrip('0') == dni: p[3] = cu[1] + cu[2] + cu[3]
    if not ps: return None
    return {'s': nom, 'l': loc.title() if loc else '', 'c': cuit, 't': tp, 'p': [[n, d, ', '.join(sorted(final(r))), c] for n, d, r, c in ps.values()], 'x': resumen(cuerpo)}
