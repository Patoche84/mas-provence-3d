"""Génère un fichier Microsoft Visio (.vsdx) éditable depuis plan_data.json.

Chaque pièce, mur, fenêtre et la terrasse est une forme Visio indépendante,
modifiable (déplacer, redimensionner, texte). Page A3 paysage, échelle 1:75.
"""
import json, zipfile, html

IN_PER_M = 39.37007874015748
SCALE = 75.0
DRAWING_SCALE = 1.0 / SCALE * IN_PER_M        # 0.524934383 in de papier pour 1 m
PAGE_W, PAGE_H = 16.53543307086614, 11.69291338582677   # A3 paysage
MARGIN_M = 0.7

D = json.load(open('plan_data.json'))

xs = [q[0] for f in D['floors'] for q in f['pts']] + [q[0] for q in D['terrace']['pts']] \
     + [q[0] for h in D['hedges'] for q in h['pts']] + [q[0] for q in D['porch']['pts']] \
     + [c[0] for s in D['walls'] for c in s['c']] + [s['p0'][0] for s in D['glass']] \
     + [D['garageDoor']['p0'][0], D['garageDoor']['p1'][0]]
zs = [q[1] for f in D['floors'] for q in f['pts']] + [q[1] for q in D['terrace']['pts']] \
     + [q[1] for h in D['hedges'] for q in h['pts']] + [q[1] for q in D['porch']['pts']] \
     + [c[2] for s in D['walls'] for c in s['c']] + [s['p0'][1] for s in D['glass']] \
     + [D['garageDoor']['p0'][1], D['garageDoor']['p1'][1]]
XMIN, ZMAX = min(xs) - MARGIN_M, max(zs) + MARGIN_M

def din(x, y):
    """(x est, z sud) metres -> (X, Y) drawing-inches, origine bas-gauche page, Y vers le haut"""
    return ((x - XMIN) * IN_PER_M, (ZMAX - y) * IN_PER_M)

def poly_shape(pts_m):
    pts = [din(x, z) for x, z in pts_m]
    xs = [p[0] for p in pts]; ys = [p[1] for p in pts]
    x0, y0 = min(xs), min(ys)
    w, h = max(xs) - x0, max(ys) - y0
    if w < 1e-6: w = 0.01
    if h < 1e-6: h = 0.01
    rel = [((px - x0) / w, (py - y0) / h) for px, py in pts]
    # Y local vers le haut : inverser
    rel = [(u, 1.0 - v) for u, v in rel]
    return x0, y0, w, h, rel

SHAPES = []   # xml fragments, ordre = z (premier = dessous)

def add_shape(pts_m, fill, line='#595959', lw=0.0138, text=None, char_size=None,
              bold=False, no_fill=False, no_line=False):
    global _id
    x0, y0, w, h, rel = poly_shape(pts_m)
    rows = []
    for i, (u, v) in enumerate(rel):
        t = 'MoveTo' if i == 0 else 'LineTo'
        rows.append(f'<Row T="{t}" IX="{i+1}"><Cell N="X" V="{u*w:.6f}"/><Cell N="Y" V="{v*h:.6f}"/></Row>')
    rows.append(f'<Row T="LineTo" IX="{len(rel)+1}"><Cell N="X" V="0"/><Cell N="Y" V="0"/></Row>')
    cells = [
        f'<Cell N="PinX" V="{x0 + w/2:.6f}"/>', f'<Cell N="PinY" V="{y0 + h/2:.6f}"/>',
        f'<Cell N="Width" V="{w:.6f}"/>', f'<Cell N="Height" V="{h:.6f}"/>',
        f'<Cell N="LocPinX" V="{w/2:.6f}"/>', f'<Cell N="LocPinY" V="{h/2:.6f}"/>',
        '<Cell N="Angle" V="0"/>', '<Cell N="FlipX" V="0"/>', '<Cell N="FlipY" V="0"/>', '<Cell N="ResizeMode" V="0"/>',
    ]
    if no_fill:
        cells.append('<Cell N="FillPattern" V="0"/>')
    else:
        cells += [f'<Cell N="FillForegnd" V="{fill}"/>', '<Cell N="FillPattern" V="1"/>']
    if no_line:
        cells.append('<Cell N="LinePattern" V="0"/>')
    else:
        cells += [f'<Cell N="LineColor" V="{line}"/>', f'<Cell N="LineWeight" V="{lw}"/>', '<Cell N="LinePattern" V="1"/>']
    if char_size:
        cells += [f'<Cell N="Char.Size" V="{char_size}"/>']
        if bold:
            cells.append('<Cell N="Char.Style" V="1"/>')
    txt = ''
    if text:
        txt = '<Text>%s</Text>' % html.escape(text).replace('\n', '&#10;')
    SHAPES.append(
        f'<Shape ID="{_id}" Type="Shape" LineStyle="0" FillStyle="0" TextStyle="0">'
        + ''.join(cells)
        + '<Section N="Geometry" IX="0">'
          '<Cell N="NoFill" V="0"/><Cell N="NoLine" V="0"/><Cell N="NoShow" V="0"/>'
          '<Cell N="NoSnap" V="0"/><Cell N="NoQuickDrag" V="0"/>'
        + ''.join(rows) + '</Section>' + txt + '</Shape>')
    _id += 1

_id = 1

# ---- 1. sols (pieces + terrasse + porche) ----
for f in D['floors']:
    add_shape(f['pts'], f['col'], text=None)
add_shape(D['terrace']['pts'], D['terrace']['col'])
add_shape(D['porch']['pts'], '#cbc3b4')

# ---- 2. haies ----
for h in D['hedges']:
    pts = h['pts']
    for i in range(len(pts) - 1):
        a, b = pts[i], pts[i + 1]
        dx, dy = b[0] - a[0], b[1] - a[1]
        L = (dx * dx + dy * dy) ** 0.5
        if L < 1e-6: continue
        nx, nz = -dy / L * h['t'] / 2, dx / L * h['t'] / 2
        add_shape([(a[0] - nx, a[1] - nz), (b[0] - nx, b[1] - nz),
                   (b[0] + nx, b[1] + nz), (a[0] + nx, a[1] + nz)],
                  '#4f6b3a', line='#3d5229', lw=0.0069)

# ---- 3. murs (empreintes) ----
for s in D['walls']:
    foot = [(c[0], c[2]) for c in s['c'][:4]]
    add_shape(foot, '#b3b3b3', line='#404040', lw=0.0104)

# ---- 4. ouvertures vitrees + porte de garage + poteaux/porte-a-faux porche ----
for p in D['glass']:
    dx, dy = p['p1'][0] - p['p0'][0], p['p1'][1] - p['p0'][1]
    L = (dx * dx + dy * dy) ** 0.5
    if L < 1e-6: continue
    nx, nz = -dy / L * p['t'] / 2, dx / L * p['t'] / 2
    add_shape([(p['p0'][0] - nx, p['p0'][1] - nz), (p['p1'][0] - nx, p['p1'][1] - nz),
               (p['p1'][0] + nx, p['p1'][1] + nz), (p['p0'][0] + nx, p['p0'][1] + nz)],
              '#9fc4d8', line='#4a7d96', lw=0.0069)
gd = D['garageDoor']
dx, dy = gd['p1'][0] - gd['p0'][0], gd['p1'][1] - gd['p0'][1]
L = (dx * dx + dy * dy) ** 0.5
nx, nz = -dy / L * gd['t'] / 2, dx / L * gd['t'] / 2
add_shape([(gd['p0'][0] - nx, gd['p0'][1] - nz), (gd['p1'][0] - nx, gd['p1'][1] - nz),
           (gd['p1'][0] + nx, gd['p1'][1] + nz), (gd['p0'][0] + nx, gd['p0'][1] + nz)],
          gd['col'], line='#404040')
for post in D['porch']['posts']:
    add_shape(post, '#8a6a48', line='#404040')

# ---- 5. etiquettes des pieces ----
for f in D['floors']:
    if f['name'] == 'ESCALIER':
        label, area = f['name'], ''
    else:
        label, area = f['name'], f['area']
    text = label + ('\n' + area if area else '')
    lx = f['lab'][0]; lz = f['lab'][1]
    big = max(q[0] for q in f['pts']) - min(q[0] for q in f['pts'])
    size = 0.1111 if big > 3.5 else 0.0833
    add_shape([(lx - 1.1, lz - 0.55), (lx + 1.1, lz - 0.55), (lx + 1.1, lz + 0.55), (lx - 1.1, lz + 0.55)],
              '#ffffff', no_fill=True, no_line=True, text=text, char_size=size)
add_shape([(6.4 - 2.2, 9.2 - 0.55), (6.4 + 2.2, 9.2 - 0.55), (6.4 + 2.2, 9.2 + 0.55), (6.4 - 2.2, 9.2 + 0.55)],
          '#ffffff', no_fill=True, no_line=True, text='TERRASSE\n53,1 m²', char_size=0.1111)

# ---- 6. cartouche ----
add_shape([(0.0, 11.9), (14.0, 11.9), (14.0, 12.45), (0.0, 12.45)], '#ffffff',
          no_fill=True, no_line=True,
          text='Mas Provence — Rez-de-chaussée — Échelle 1:75 — Plancher n° 132 (LACOMBE, Pernes-les-Fontaines)',
          char_size=0.1667, bold=True)

page1 = ('<?xml version="1.0" encoding="utf-8" standalone="yes"?>'
         '<PageContents xmlns="http://schemas.microsoft.com/office/visio/2012/main" '
         'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships" xml:space="preserve">'
         '<Shapes>' + ''.join(SHAPES) + '</Shapes></PageContents>')

pages_xml = ('<?xml version="1.0" encoding="utf-8" standalone="yes"?>'
             '<Pages xmlns="http://schemas.microsoft.com/office/visio/2012/main" '
             'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships" xml:space="preserve">'
             '<Page ID="0" NameU="RdC" Name="RdC" ViewScale="0.524934383" ViewCenterX="8.2" ViewCenterY="5.8">'
             '<PageSheet LineStyle="0" FillStyle="0" TextStyle="0">'
             '<Cell N="PageWidth" V="16.53543307086614"/>'
             '<Cell N="PageHeight" V="11.69291338582677"/>'
             '<Cell N="ShdwOffsetX" V="0.125"/>'
             '<Cell N="ShdwOffsetY" V="-0.125"/>'
             '<Cell N="PageScale" V="39.37007874015748" U="M"/>'
             f'<Cell N="DrawingScale" V="{DRAWING_SCALE:.12f}" U="IN"/>'
             '<Cell N="DrawingSizeType" V="3"/>'
             '<Cell N="DrawingScaleType" V="3"/>'
             '<Cell N="InhibitSnap" V="0"/>'
             '<Cell N="PageLockReplace" V="0"/>'
             '<Cell N="PageLockDuplicate" V="0"/>'
             '<Cell N="UIVisibility" V="0"/>'
             '</PageSheet><Rel r:id="rId1"/></Page></Pages>')

document_xml = ('<?xml version="1.0" encoding="utf-8" standalone="yes"?>'
                '<VisioDocument xmlns="http://schemas.microsoft.com/office/visio/2012/main" xml:space="preserve">'
                '<DocumentSettings TopPage="0" DefaultTextStyle="0" DefaultLineStyle="0" '
                'DefaultFillStyle="0" DefaultGuideStyle="0">'
                '<GlueSettings>9</GlueSettings><SnapSettings>65847</SnapSettings>'
                '<SnapExtensions>34</SnapExtensions></DocumentSettings>'
                '<StyleSheets>'
                '<StyleSheet ID="0" NameU="No Style" Name="No Style">'
                '<Cell N="EnableLineProps" V="1"/><Cell N="EnableFillProps" V="1"/><Cell N="EnableTextProps" V="1"/>'
                '<Cell N="LineWeight" V="0.01041666666666667"/><Cell N="LineColor" V="#000000"/>'
                '<Cell N="LinePattern" V="1"/><Cell N="Rounding" V="0"/>'
                '<Cell N="FillForegnd" V="#ffffff"/><Cell N="FillBkgnd" V="#ffffff"/><Cell N="FillPattern" V="1"/>'
                '<Cell N="Char.Size" V="0.1666666666666667"/>'
                '<Section N="Character"><Row IX="0"><Cell N="Font" V="Calibri"/><Cell N="Color" V="#000000"/>'
                '<Cell N="Style" V="0"/><Cell N="Size" V="0.1666666666666667"/></Row></Section>'
                '<Section N="Paragraph"><Row IX="0"><Cell N="HorzAlign" V="1"/></Row></Section>'
                '<Section N="Tabs"/></StyleSheet>'
                '</StyleSheets></VisioDocument>')

content_types = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
                 '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
                 '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
                 '<Default Extension="xml" ContentType="application/xml"/>'
                 '<Override PartName="/visio/document.xml" ContentType="application/vnd.ms-visio.drawing.main+xml"/>'
                 '<Override PartName="/visio/pages/pages.xml" ContentType="application/vnd.ms-visio.pages+xml"/>'
                 '<Override PartName="/visio/pages/page1.xml" ContentType="application/vnd.ms-visio.page+xml"/>'
                 '<Override PartName="/docProps/core.xml" ContentType="application/vnd.openxmlformats-package.core-properties+xml"/>'
                 '<Override PartName="/docProps/app.xml" ContentType="application/vnd.openxmlformats-officedocument.extended-properties+xml"/>'
                 '</Types>')

rels_root = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
             '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
             '<Relationship Id="rId1" Type="http://schemas.microsoft.com/visio/2010/relationships/document" Target="visio/document.xml"/>'
             '<Relationship Id="rId2" Type="http://schemas.openxmlformats.org/package/2006/relationships/metadata/core-properties" Target="docProps/core.xml"/>'
             '<Relationship Id="rId3" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/extended-properties" Target="docProps/app.xml"/>'
             '</Relationships>')

rels_doc = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
            '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
            '<Relationship Id="rId1" Type="http://schemas.microsoft.com/visio/2010/relationships/pages" Target="pages/pages.xml"/>'
            '</Relationships>')

rels_pages = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
              '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
              '<Relationship Id="rId1" Type="http://schemas.microsoft.com/visio/2010/relationships/page" Target="page1.xml"/>'
              '</Relationships>')

core = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<cp:coreProperties xmlns:cp="http://schemas.openxmlformats.org/package/2006/metadata/core-properties" '
        'xmlns:dc="http://purl.org/dc/elements/1.1/" xmlns:dcterms="http://purl.org/dc/terms/" '
        'xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance">'
        '<dc:title>Mas Provence - Rez-de-chaussee (plan 132)</dc:title>'
        '<dc:subject>Plan 3D / Visio</dc:subject><dc:creator>Vibe Agent</dc:creator>'
        '</cp:coreProperties>')

app = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
       '<Properties xmlns="http://schemas.openxmlformats.org/officeDocument/2006/extended-properties" '
       'xmlns:vt="http://schemas.openxmlformats.org/officeDocument/2006/docPropsVTypes">'
       '<Application>Microsoft Visio</Application></Properties>')

OUT = 'mas-provence-rdc.vsdx'
with zipfile.ZipFile(OUT, 'w', zipfile.ZIP_DEFLATED) as z:
    z.writestr('[Content_Types].xml', content_types)
    z.writestr('_rels/.rels', rels_root)
    z.writestr('docProps/core.xml', core)
    z.writestr('docProps/app.xml', app)
    z.writestr('visio/document.xml', document_xml)
    z.writestr('visio/_rels/document.xml.rels', rels_doc)
    z.writestr('visio/pages/pages.xml', pages_xml)
    z.writestr('visio/pages/_rels/pages.xml.rels', rels_pages)
    z.writestr('visio/pages/page1.xml', page1)

print('OK ->', OUT, '| shapes:', len(SHAPES))
