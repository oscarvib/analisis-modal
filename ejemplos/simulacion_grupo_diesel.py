# Simulación de análisis modal experimental: grupo diésel-generador con doble etapa de aislamiento
# 4 sólidos rígidos (6 gdl c/u, en su CdG): MOTOR, GENERADOR, BANCADA, POLIN  -> 24 gdl
# Ejes: X longitudinal (proa), Y transversal (babor), Z vertical. Unidades SI.
import numpy as np, json, base64, uuid, datetime

rng = np.random.default_rng(7)
G = 9.80665

def box_inertia(m, L, W, H):
    return np.diag([m*(W**2+H**2)/12, m*(L**2+H**2)/12, m*(L**2+W**2)/12])

# ---------------- sólidos: nombre, masa, CdG, dimensiones (para inercia) y caja de geometría
bodies = {
 'MOTOR':     dict(m=3200., cg=np.array([0.00, 0.0, 0.95]), dim=(2.4, 1.10, 1.30), box=((-1.2, 1.2), (-0.55, 0.55), (0.30, 1.70))),
 'GENERADOR': dict(m=1800., cg=np.array([2.15, 0.0, 0.85]), dim=(1.5, 1.00, 1.10), box=((1.40, 2.90), (-0.50, 0.50), (0.30, 1.40))),
 'BANCADA':   dict(m=1500., cg=np.array([0.70, 0.0, 0.15]), dim=(4.6, 1.30, 0.30), box=None),
 'POLIN':     dict(m=5000., cg=np.array([0.70, 0.0, -0.20]), dim=(5.0, 1.60, 0.40), box=None),
}
# inercias (motor: algo mayor que una caja maciza en balance por la masa alta del bloque)
for k, b in bodies.items():
    b['I'] = box_inertia(b['m'], *b['dim'])
bodies['MOTOR']['I'] *= np.diag([1.15, 1.0, 1.0])
names = list(bodies); idx = {n: 6*i for i, n in enumerate(names)}; ND = 6*len(names)

def T(body, p):
    """matriz 3x6: desplazamiento del punto p (global) en función de los gdl del sólido"""
    r = p - bodies[body]['cg']
    S = np.array([[0, -r[2], r[1]], [r[2], 0, -r[0]], [-r[1], r[0], 0]])
    return np.hstack([np.eye(3), -S])

M = np.zeros((ND, ND))
for n, b in bodies.items():
    i = idx[n]; M[i:i+3, i:i+3] = b['m']*np.eye(3); M[i+3:i+6, i+3:i+6] = b['I']

K = np.zeros((ND, ND), complex)   # rigidez compleja k(1+jη)
springs = []
def spring(a, b, p, k, eta):
    p = np.array(p, float); k = np.diag(k)*(1+1j*eta)
    La = np.zeros((3, ND), complex); La[:, idx[a]:idx[a]+6] = T(a, p)
    if b is not None: La[:, idx[b]:idx[b]+6] -= T(b, p)
    K[:] += La.T @ k @ La
    springs.append((a, b, p))

# tacos del motor (4) — elastómero, η = 0.10
for x in (-0.90, 0.90):
    for y in (-0.55, 0.55):
        spring('MOTOR', 'BANCADA', (x, y, 0.30), (1.8e6, 1.6e6, 2.8e6), 0.10)
# unión atornillada generador-bancada (muy rígida)
for x in (1.60, 2.70):
    for y in (-0.45, 0.45):
        spring('GENERADOR', 'BANCADA', (x, y, 0.30), (1.5e8, 1.5e8, 2.5e8), 0.02)
# tacos de la bancada al polín (6) — η = 0.12
for x in (-1.40, 0.70, 2.80):
    for y in (-0.65, 0.65):
        spring('BANCADA', 'POLIN', (x, y, 0.0), (5.0e6, 4.5e6, 9.0e6), 0.12)
# polín sobre el casco (rigidez local de la estructura del buque)
for x in (-1.80, 3.20):
    for y in (-0.80, 0.80):
        spring('POLIN', None, (x, y, -0.40), (6.0e7, 4.0e7, 9.0e7), 0.03)

# ---------------- modos "verdaderos" (problema de autovalores con rigidez compleja)
lam, V = np.linalg.eig(np.linalg.solve(M, K))
order = np.argsort(lam.real); lam = lam[order]; V = V[:, order]
true_modes = []
for l in lam:
    w = np.sqrt(l)            # s^2 = -l  ->  ω² (1+jη)
    fn = np.sqrt(l.real)/2/np.pi; eta = l.imag/l.real
    true_modes.append((fn, eta/2*100))

# ---------------- geometría (puntos por componente, coordenadas globales con origen 0)
def box_pts(bx):
    (x0, x1), (y0, y1), (z0, z1) = bx
    return [(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0), (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)]
box_lines = [(1,2),(2,3),(3,4),(4,1),(5,6),(6,7),(7,8),(8,5),(1,5),(2,6),(3,7),(4,8)]
geo = {}; lines = []
for n in ('MOTOR', 'GENERADOR'):
    geo[n] = box_pts(bodies[n]['box']); lines += [(f'{n}:{a}', f'{n}:{b}') for a, b in box_lines]
# bancada: dos largueros (ala superior medida z=0.30 y ala inferior z=0)
bx = (-1.6, 0.7, 3.0); by = (-0.65, 0.65)
bp = []
for zz in (0.30, 0.0):
    for y in by:
        for x in bx: bp.append((x, y, zz))
geo['BANCADA'] = bp   # 1-3 larguero estribor sup., 4-6 babor sup., 7-9 estr. inf., 10-12 babor inf.
for base in (0, 3, 6, 9):
    lines += [(f'BANCADA:{base+1}', f'BANCADA:{base+2}'), (f'BANCADA:{base+2}', f'BANCADA:{base+3}')]
for i in range(1, 7): lines.append((f'BANCADA:{i}', f'BANCADA:{i+6}'))
for a, b in ((1, 4), (3, 6), (7, 10), (9, 12), (2, 5)): lines.append((f'BANCADA:{a}', f'BANCADA:{b}'))
# polín: ala superior medida (z=0) e inferior (z=-0.40)
px = (-1.8, 0.7, 3.2); py = (-0.8, 0.8); pp = []
for zz in (0.0, -0.40):
    for y in py:
        for x in px: pp.append((x, y, zz))
geo['POLIN'] = pp
for base in (0, 3, 6, 9):
    lines += [(f'POLIN:{base+1}', f'POLIN:{base+2}'), (f'POLIN:{base+2}', f'POLIN:{base+3}')]
for i in range(1, 7): lines.append((f'POLIN:{i}', f'POLIN:{i+6}'))
for a, b in ((1, 4), (3, 6), (7, 10), (9, 12)): lines.append((f'POLIN:{a}', f'POLIN:{b}'))

# puntos medidos (acelerómetros triaxiales)
meas = [('MOTOR', i) for i in range(1, 9)] + [('GENERADOR', i) for i in range(1, 9)] + \
       [('BANCADA', i) for i in range(1, 7)] + [('POLIN', i) for i in range(1, 7)]
refs = [('MOTOR', 7, '+Y'), ('MOTOR', 7, '+Z')]   # esquina superior popa-babor del motor... (x=+1.2,y=+0.55,z=1.7)
AX = {'X': 0, 'Y': 1, 'Z': 2}

def dof_row(comp, pt, d):
    p = np.array(geo[comp][pt-1]); row = np.zeros(ND)
    row[idx[comp]:idx[comp]+6] = T(comp, p)[AX[d[1]]] * (1 if d[0] == '+' else -1)
    return row

# ---------------- FRF (acelerancia g/N) 0–200 Hz, Δf = 0.125 Hz
df = 0.125; f = np.arange(0, 200 + df/2, df); w = 2*np.pi*f
frfs = []
for (rc, rp, rd) in refs:
    fr = dof_row(rc, rp, rd)
    X = np.zeros((len(f), ND), complex)
    for k, wk in enumerate(w):
        X[k] = np.linalg.solve(K - wk**2*M, fr)
    for comp, pt in meas:
        for d in ('+X', '+Y', '+Z'):
            h = X @ dof_row(comp, pt, d)          # receptancia m/N
            a = -(w**2)*h/G                       # acelerancia g/N
            # "medida": ruido multiplicativo (~1.5 %) + ruido de fondo, y algo de incoherencia a baja frecuencia
            floor = 2e-6*(1 + 4*np.exp(-f/3))
            noise = (rng.normal(0, 1, len(f)) + 1j*rng.normal(0, 1, len(f)))
            am = a*(1 + 0.015*(rng.normal(0, 1, len(f)) + 1j*rng.normal(0, 1, len(f)))) + floor*noise/np.sqrt(2)
            am[0] = 0
            frfs.append(dict(ref=(rc, rp, rd), resp=(comp, pt, d), data=am))

# ---------------- proyecto .modal
def b64(a): return base64.b64encode(np.asarray(a, np.float32).tobytes()).decode()
uid = lambda: uuid.uuid4().hex[:8]
now = datetime.datetime(2026, 12, 20, 15, 0, 0).isoformat() + 'Z'
cols = {'MOTOR': '#c2571a', 'GENERADOR': '#5560c9', 'BANCADA': '#0f6e6e', 'POLIN': '#7d8a85'}
PAL = ['#0f6e6e', '#c2571a', '#5560c9', '#7d9a2b', '#b4417e', '#2f8fc9', '#a8782a', '#6c4fa3', '#3d9c74', '#c94a4a']
folders = []; metas = []; data = {}
for k, (rc, rp, rd) in enumerate(refs):
    fid = uid(); folders.append({'id': fid, 'name': f'Martillo {rc}:{rp}:{rd}'})
    for j, F in enumerate([x for x in frfs if x['ref'] == (rc, rp, rd)]):
        i = uid(); c, p, d = F['resp']
        metas.append(dict(id=i, name=f'{c}:{p}:{d} / {rc}:{rp}:{rd}', folder=fid, use=(k == 0), fType=4, typeName='FRF', complex=True,
            resp={'c': c, 'p': str(p), 'd': d}, ref={'c': rc, 'p': str(rp), 'd': rd}, yUnit='g', dUnit='N', yLabel='Acceleration',
            ySpec=12, dSpec=13, n=len(f), f0=0.0, df=df, even=True, file='simulacion_grupo_diesel', id1=f'{c}:{p}:{d}',
            id2='Simulado (24 gdl, histerético)', date='20-dic-2026', color=PAL[j % len(PAL)], src=None))
        data[i] = {'re': b64(F['data'].real), 'im': b64(F['data'].imag), 'f': None, 'coh': None}

desc = ('Ensayo simulado: grupo diésel-generador con doble aislamiento. MOTOR (3200 kg) sobre 4 tacos (η 0,10) a la BANCADA '
        '(1500 kg) con el GENERADOR atornillado (1800 kg); bancada sobre 6 tacos (η 0,12) al POLIN (5000 kg) apoyado en el casco. '
        'Acelerómetros triaxiales; dos golpes de martillo en MOTOR:7 (+Y y +Z). Modos de referencia (f Hz / ζ %): ' +
        '; '.join(f'{fn:.2f}/{z:.2f}' for fn, z in true_modes))
proj = dict(app='analisis-modal', version=1, name='Grupo diésel — doble aislamiento (simulado)', desc=desc, created=now, modified=now,
    geo={'comps': [{'name': n, 'color': cols[n], 'origin': [0, 0, 0], 'points': [{'id': str(i+1), 'x': p[0], 'y': p[1], 'z': p[2]} for i, p in enumerate(geo[n])]} for n in geo],
         'lines': [{'a': a, 'b': b} for a, b in lines]},
    folders=folders, frfs=metas,
    ana=dict(f1=2, f2=60, N=60, zmax=15, tolF=1, tolZ=5, autoK=5, kind=2, unitFac=9.80665, low=True, up=True, selPoles=[], stabIds=None, fitIds=None),
    imp=None, data=data, hasModes=False)
json.dump(proj, open('/home/claude/sim/grupo_diesel_doble_aislamiento.modal', 'w'))
json.dump({'app': 'analisis-modal-geo', 'version': 1, 'geo': proj['geo']}, open('/home/claude/sim/grupo_diesel.geo.json', 'w'), indent=1)
json.dump({'modes': true_modes}, open('/home/claude/sim/true_modes.json', 'w'))
for i, (fn, z) in enumerate(true_modes): print(f'{i+1:2d}  {fn:8.2f} Hz  ζ={z:5.2f} %')
print(len(metas), 'FRF;', len(lines), 'líneas')
