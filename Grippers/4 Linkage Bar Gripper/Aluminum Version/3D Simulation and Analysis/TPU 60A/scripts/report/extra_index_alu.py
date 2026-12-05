"""Text blocks of the Aluminium Version's '3D Simulation and Analysis/README.md' (extra_index_alu.json), from the three
grades' numbers and the PETG Version's. python extra_index_alu.py NUMBERS_DIR PETG_NUMBERS_DIR OUT.json"""
import json, sys

ND, PD, OUT = sys.argv[1:4]
G3 = ('95A', '85A', '60A')
CASES = ('Can355_Side', 'OliveOil1L_Side', 'Chartreuse700_Side')
NAME = {'Can355_Side': 'can', 'OliveOil1L_Side': 'oil bottle', 'Chartreuse700_Side': 'Chartreuse'}
N = {g: json.load(open(f'{ND}/numbers_{g}.json')) for g in G3}
Q = {g: json.load(open(f'{PD}/numbers_{g}.json')) for g in G3}
ren = {'gear arms': 'arms', 'worm wheels': 'wheels', 'frame plates': 'plates'}
QP = {g: {c: {ren.get(k, k): v for k, v in Q[g]['_parts'][c].items()} for c in Q[g]['_parts']} for g in G3}


def f(v, n=2):
    return ('%.' + str(n) + 'f') % v


def rng(vals, n=2, unit=''):
    lo, hi = min(vals), max(vals)
    a, b = f(lo, n), f(hi, n)
    return (a if a == b else a + ' to ' + b) + unit


def short(g):
    n = N[g]; r = N['95A']
    e = [n[c]['tpu_e3'] for c in CASES]
    if g == '95A':
        return 'the stiffest pad: short contact, strains of %s, where the linear model is reliable' % rng(e, 0, ' %')
    sq = [n[c]['sq_mid'] / r[c]['sq_mid'] for c in CASES]; ln = [n[c]['contact_len'] / r[c]['contact_len'] for c in CASES]
    s = 'a contact %s times longer and %s times the squeeze of 95A, at %s strain' % (rng(ln, 1), rng(sq, 1), rng(e, 0, ' %'))
    if max(e) > 30:
        s += ', far past the range of the linear model: its pad numbers are rough indications only'
    return s


X = {'short_95': short('95A'), 'short_85': short('85A'), 'short_60': short('60A')}
holds = {g: [c for c in CASES if N[g][c]['mu'] > 0.5] for g in G3}
lk = {g: max(N[g]['_parts'][c]['links'][0] for c in CASES) for g in G3}
ch = 'Chartreuse700_Side'; oi = 'OliveOil1L_Side'
ch_txt = []
ch_txt.append('- **The aluminium parts hardly change.** The motor sets the grip force and the container\'s weight sets the load across the plates, whatever the pad\'s stiffness. '
              'The links reach %s MPa von Mises with the Chartreuse (95A, 85A, 60A), a safety factor of about %.0f against the 276 MPa yield. The jaw\'s sharp-corner peak at the oil bottle\'s corner changes most: %s MPa.' % (
                  ', '.join(f(N[g]['_parts'][ch]['links'][0], 1) for g in G3), 276.0 / max(lk.values()), ', '.join(f(N[g][oi]['jaw_vm'], 1) for g in G3)))
ch_txt.append('- **Softer pads need less friction.** The jaws close further past first touch (%s), so the pads lean a little less and touch over a longer length, and less friction is lost to the squeeze-out. '
              'The oil bottle needs a friction coefficient of %s and the Chartreuse %s (95A, 85A, 60A). %s' % (
                  '; '.join('%s° with %s' % (rng([N[g][c]['closing'] for c in CASES], 1), g) for g in G3),
                  ', '.join(f(N[g][oi]['mu'], 2) for g in G3), ', '.join(f(N[g][ch]['mu'], 2) for g in G3),
                  'Every grade holds every container at 0.5.' if not any(holds.values()) else
                  ' '.join('With %s the %s needs more than 0.5.' % (g, ' and the '.join(NAME[c] for c in holds[g])) for g in G3 if holds[g])))
ch_txt.append('- **The pads work harder.** Squeeze, contact length and strain grow as the modulus falls, and the peak contact pressure drops. The friction that carries the weight rolls the softer pads further, so the pressure grows more toward the pad\'s top edge.')
ch_txt.append('- **The glue line stays lightly loaded.** Its largest tension and shear (oil bottle) are %s MPa (95A, 85A, 60A), against 12 MPa for a cyanoacrylate lap joint on aluminium.' % (
    ', '.join('%s / %s' % (f(N[g][oi]['bond_t']), f(N[g][oi]['bond_s'])) for g in G3)))
X['changes'] = '\n'.join(ch_txt)
gr = [N[g][c]['grip'] / Q[g][c]['grip'] for g in G3 for c in CASES]
pt = []
pt.append('- **More grip.** The aluminium worm takes the N20\'s full stall torque, 3.0 kg·cm, where the PETG Version\'s printed worm limited it to 2.2 kg·cm. Each jaw grips %s times as hard with the same pads.' % rng(gr, 2))
pt.append('- **Bottles that slipped now hold.** With TPU 95A pads the friction coefficient needed is %s here (can, oil bottle, Chartreuse), against %s in the PETG Version, where both bottles slipped at 0.5.' % (
    ', '.join(f(N['95A'][c]['mu'], 2) for c in CASES), ', '.join(f(Q['95A'][c]['mu'], 2) for c in CASES)))
pt.append('- **Far stiffer and stronger parts.** The links\' stress is about the same in both builds (the weight sets it), but aluminium yields at 276 MPa against the 45 MPa strength of printed PETG, and it is 34 times stiffer: the jaws move %s mm relative to their pins instead of %s mm (TPU 95A).' % (
    rng([N['95A'][c]['disp'] for c in CASES], 3), rng([Q['95A'][c]['disp'] for c in CASES], 2)))
pt.append('- **A glued, wrap-around pad.** The pads cannot be printed onto aluminium, so they wrap the jaw tips and are glued on, over 1941 mm² instead of the printed bond\'s 953 mm². The flanges make the pad roll less under the weight, but the squeezed pad pushes them off the finger, so the glue line sees more tension than the printed bond (up to %s MPa, against %s MPa), still far below what a glue joint takes.' % (
    f(max(N[g][c]['bond_t'] for g in G3 for c in CASES)), f(max(Q[g][c]['bond_t'] for g in G3 for c in CASES))))
X['petg'] = '\n'.join(pt)
json.dump(X, open(OUT, 'w'), indent=1, ensure_ascii=False)
print('written', OUT, sorted(X))
