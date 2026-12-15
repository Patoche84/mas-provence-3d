import json, numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d.art3d import Poly3DCollection

D = json.load(open('plan_data.json'))

def box_faces(c):
    idx = [(0,1,2,3),(4,7,6,5),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)]
    return [[c[i] for i in f] for f in idx]

def collect(with_roof=False):
    faces, cols = [], []
    for s in D['walls']:
        for f in box_faces(s['c']):
            faces.append(f); cols.append(s['col'])
    for p in D['glass']:
        x0,z0 = p['p0']; x1,z1 = p['p1']
        c = [[x0,p['y0'],z0],[x1,p['y0'],z1],[x1,p['y1'],z1],[x0,p['y1'],z0]]
        faces.append(c); cols.append('#9fc4d8')
    for f in D['floors']:
        pts = [[q[0], 0.02, q[1]] for q in f['pts']]
        faces.append(pts); cols.append(f['col'])
    t = D['terrace']
    faces.append([[q[0], -0.18, q[1]] for q in t['pts']]); cols.append(t['col'])
    for h in D['hedges']:
        pts = h['pts']
        for i in range(len(pts)-1):
            a, b = pts[i], pts[i+1]
            c = [[a[0],0,a[1]],[b[0],0,b[1]],[b[0],h['h'],b[1]],[a[0],h['h'],a[1]]]
            faces.append(c); cols.append('#4f6b3a')
    if with_roof:
        for r in D['roofs']:
            p = r['pts']
            xs=[q[0] for q in p]; zs=[q[1] for q in p]
            x0,x1,z0,z1 = min(xs)-0.35, max(xs)+0.35, min(zs)-0.35, max(zs)+0.35
            H, RH = 2.60, 1.5
            xm, zm = (x0+x1)/2, (z0+z1)/2
            if (x1-x0) >= (z1-z0):
                quads = [[[x0,H,z0],[x1,H,z0],[xm,H+RH,zm]],[[x1,H,z0],[x1,H,z1],[xm,H+RH,zm]],
                         [[x1,H,z1],[x0,H,z1],[xm,H+RH,zm]],[[x0,H,z1],[x0,H,z0],[xm,H+RH,zm]]]
            else:
                quads = [[[x0,H,z0],[xm,H+RH,zm],[x1,H,z0]],[[x1,H,z0],[xm,H+RH,zm],[x1,H,z1]],
                         [[x1,H,z1],[xm,H+RH,zm],[x0,H,z1]],[[x0,H,z1],[xm,H+RH,zm],[x0,H,z0]]]
            for q in quads:
                faces.append(q); cols.append('#a8552e')
    return faces, cols

def shade(cols, azim):
    # simple azimuth-based shading for depth cue
    k = 0.82 + 0.18*np.cos(np.radians(azim))
    out = []
    for c in cols:
        c = c.lstrip('#')
        r,g,b = (int(c[i:i+2],16) for i in (0,2,4))
        out.append((min(1,r/255*k), min(1,g/255*k), min(1,b/255*k)))
    return out

def render(name, elev, azim, with_roof, labels=True, title=''):
    faces, cols = collect(with_roof)
    fig = plt.figure(figsize=(12.5, 8.2), dpi=150)
    ax = fig.add_subplot(111, projection='3d')
    pc = Poly3DCollection(faces, facecolors=shade(cols, azim), edgecolors='none')
    ax.add_collection3d(pc)
    if labels:
        for f in D['floors']:
            if f['name'] == 'ESCALIER': continue
            lx = np.mean([q[0] for q in f['pts']]); lz = np.mean([q[1] for q in f['pts']])
            ax.text(lx, lz, 2.85, f['name'] + ('\n'+f['area'] if f['area'] else ''),
                    fontsize=6.5, ha='center', color='white',
                    bbox=dict(boxstyle='round,pad=0.25', fc='#101418', alpha=0.75, ec='none'))
    ax.set_xlim(-6.5, 24); ax.set_ylim(-6, 16); ax.set_zlim(-3, 10)
    ax.set_box_aspect((28, 22, 13))
    ax.view_init(elev=elev, azim=azim)
    ax.set_axis_off()
    ax.set_title(title, fontsize=13, color='#333', pad=2)
    plt.tight_layout()
    fig.savefig(name, facecolor='white')
    plt.close(fig)
    print('saved', name)

render('apercu_perspective.png', 24, -52, False, True, 'Mas Provence — RdC 115,6 m² + garage — vue perspective (toiture retirée)')
render('apercu_aerienne.png', 55, -85, True, False, 'Vue aérienne avec toiture')
