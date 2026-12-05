"""Results_Aluminum.md, the one-page summary of the Aluminium Version's 3D analysis, written from the three grades'
numbers (alu/numbers_<g>.json) and the PETG Version's (numbers_<g>.json). Every number on the page is computed here.
python results_alu.py NUMBERS_DIR PETG_NUMBERS_DIR MAIN_GRADE OUT.md"""
import json, sys, math

ND, PD, MAIN, OUT = sys.argv[1:5]
G3 = ('95A', '85A', '60A')
CASES = ('Can355_Side', 'OliveOil1L_Side', 'Chartreuse700_Side')
NAME = {'Can355_Side': 'can', 'OliveOil1L_Side': 'olive-oil bottle', 'Chartreuse700_Side': 'Chartreuse'}
N = {g: json.load(open(f'{ND}/numbers_{g}.json')) for g in G3}
Q = {g: json.load(open(f'{PD}/numbers_{g}.json')) for g in G3}
ren = {'gear arms': 'arms', 'worm wheels': 'wheels', 'frame plates': 'plates'}
QP = {g: {c: {ren.get(k, k): v for k, v in Q[g]['_parts'][c].items()} for c in Q[g]['_parts']} for g in G3}
AP = {g: N[g]['_parts'] for g in G3}
YIELD, PETG_S, KGCM, g0, MU = 276.0, 45.0, 98.0665, 9.80665, 0.5
MASS = {'Can355_Side': 0.394, 'OliveOil1L_Side': 1.495, 'Chartreuse700_Side': 1.350}
T0, TS, I0, IS, NNL = 3.0, 3.0, 0.06, 0.75, 60.0
cur = lambda T: I0 + (IS - I0) * T / TS
rpm = lambda T: NNL * (1 - T / TS)
E = {'95A': 26.0, '85A': 12.0, '60A': 3.61}
ch, oi, ca = 'Chartreuse700_Side', 'OliveOil1L_Side', 'Can355_Side'


def f(v, n=2):
    return ('%.' + str(n) + 'f') % v


def rng(vals, n=2, unit=''):
    lo, hi = min(vals), max(vals)
    a, b = f(lo, n), f(hi, n)
    return (a if a == b else a + ' to ' + b) + unit


def eta(mu, lam=math.atan(1 / 7.0), an=math.radians(20)):
    return math.tan(lam) / math.tan(lam + math.atan(mu / math.cos(an)))


def trio(g, key, n=2, src=None, bold_over=None):
    d = (src or N)[g]
    out = []
    for c in CASES:
        s = f(d[c][key], n)
        out.append('**%s**' % s if bold_over is not None and d[c][key] > bold_over else s)
    return ' / '.join(out)


def hold(g, c, src=None, T=T0):
    d = (src or N)[g][c]; cap = math.sqrt(max((MU * d['N_normal']) ** 2 - d['f_inplane'] ** 2, 0.0))
    return T / cap * (g0 / 2.0), cap          # kg.cm per kg of payload; weight friction per pad the pads hold at T


Tneed = {g: {c: hold(g, c)[0] * MASS[c] for c in CASES} for g in G3}
CAP = {g: {c: 2 * hold(g, c)[1] / g0 for c in CASES} for g in G3}
slips = {g: [c for c in CASES if N[g][c]['mu'] > 0.5] for g in G3}
e3 = {g: [N[g][c]['tpu_e3'] for c in CASES] for g in G3}
grip_r = [N[g][c]['grip'] / Q[g][c]['grip'] for g in G3 for c in CASES]
lk = {g: max(AP[g][c]['links'][0] for c in CASES) for g in G3}
pl = {g: max(AP[g][c]['plates'][0] for c in CASES) for g in G3}
wm = max(AP[g][c]['worm'][0] for g in G3 for c in CASES)
groups = ('jaws', 'links', 'arms', 'wheels', 'plates')
sfmin = min(YIELD / max(AP[g][c][k][0] for c in CASES) for g in G3 for k in groups)
gtop = max(groups, key=lambda k: max(AP[MAIN][c][k][0] for c in CASES))
GN = {'jaws': 'jaws', 'links': 'links', 'arms': 'gear arms', 'wheels': 'worm wheels', 'plates': 'frame plates'}
L = []
L += ['# Simulation results: 4 linkage bar gripper, aluminium version', '',
      'This page sums up the 3D finite-element analysis (FEA) of the aluminium build of the gripper, [`Assembly_GripperV5d6_N20_AluminumSheet.step`](CAD/Step%20Files/Assemblies/Assembly_GripperV5d6_N20_AluminumSheet.step) (Gripper V5.6, N20 motor). '
      'It repeats the [PETG Version\'s analysis](../PETG%20Version/Results_PETG.md) with the same containers and the same method, and answers four questions:', '',
      '1. **Which TPU should the pads be: 95A, 85A or 60A?** ([section 2](#2-tpu-pad-grades-95a-85a-and-60a-compared))',
      '2. **How hard do different loads work the aluminium parts?** ([section 3](#3-the-aluminium-parts-under-different-loads))',
      '3. **How does the N20 motor behave with different loads?** ([section 4](#4-the-n20-motor-at-different-loads))',
      '4. **What changes against the PETG Version?** ([section 5](#5-petg-and-aluminium-compared))', '',
      '> **Status:** an engineering estimate from simulation. Nothing has been load-tested yet, and no safety factor is applied to any number on this page; the safety factors quoted are the aluminium\'s yield strength divided by the computed stress.', '',
      '## Contents', '',
      '1. [The set-up in brief](#1-the-set-up-in-brief)', '2. [TPU pad grades 95A, 85A and 60A compared](#2-tpu-pad-grades-95a-85a-and-60a-compared)',
      '3. [The aluminium parts under different loads](#3-the-aluminium-parts-under-different-loads)', '4. [The N20 motor at different loads](#4-the-n20-motor-at-different-loads)',
      '5. [PETG and aluminium compared](#5-petg-and-aluminium-compared)', '6. [Recommendations](#6-recommendations)', '7. [Limitations and simple tests](#7-limitations-and-simple-tests)', '8. [Sources](#8-sources)', '']
# ---------------------------------------------------------------- main findings
allhold = {g: not slips[g] for g in G3}
L += ['## Main findings', '',
      '- **The aluminium parts are far from yielding.** Apart from the worm, every part keeps a safety factor of %.0f or more against the 276 MPa yield of 6061-T6, with every pad grade and load. The links, the most stressed finger parts, reach %s MPa with the Chartreuse; the frame plates %s MPa at their screws.' % (
          sfmin, rng([lk[g] for g in G3], 1), rng([pl[g] for g in G3], 1)),
      '- **The motor can push to stall, and the bottles hold.** The aluminium worm takes the N20\'s full 3.0 kg·cm, where the PETG Version\'s printed worm limited it to 2.2 kg·cm. Each jaw grips %s times as hard, and %s.' % (
          rng(grip_r, 2), 'every container holds at a pad friction coefficient of 0.5 with every grade' if all(allhold.values()) else
          '; '.join('with TPU %s %s' % (g, 'every container holds at 0.5' if allhold[g] else 'the %s needs more than 0.5' % ' and the '.join(NAME[c] for c in slips[g])) for g in G3)),
      '- **TPU %s is the pad to start with.** %s' % (MAIN, {
          '95A': 'It holds all three containers at strains near 10 %, where a linear model is reliable, and it squeezes least. TPU 85A gives more friction margin on the oil bottle at strains a linear model still describes fairly.',
          '85A': 'It holds all three containers with more friction margin than 95A, at strains a linear model still describes fairly on round containers.',
          '60A': 'It grips best on paper, but it is squeezed far beyond what the model can describe.'}[MAIN]),
      '- **The pads are glued, and the glue line is lightly loaded.** Each pad wraps the tip of its jaw and is glued over 1941 mm². The largest tension across the glue is %s MPa and the largest shear %s MPa, against 12 MPa for a cyanoacrylate lap joint on aluminium.' % (
          f(max(N[g][c]['bond_t'] for g in G3 for c in CASES)), f(max(N[g][c]['bond_s'] for g in G3 for c in CASES))),
      '- **Mind the worm drive and the motor.** Every load here assumes a worm friction coefficient of 0.25. Bare, dry aluminium on aluminium galls and would waste most of the motor\'s torque, so the worm needs grease or a bronze or brass wheel. And nothing stops the motor before it stalls at 0.75 A: switch it off once the jaws stop; the self-locking worm keeps the grip.', '']
# ---------------------------------------------------------------- 1. set-up
L += ['## 1. The set-up in brief', '',
      '**The gripper.** The same linkage as the PETG Version: each finger is a four-bar linkage (a jaw, a front and a back link, a front and a back gear arm), driven by a 12 V N20 gear motor (60 RPM) through a single-start worm and two 26-tooth worm wheels. '
      'Every designed part is taken as **6061-T6 aluminium**, the worm and worm wheels included; the frame plates are flat 6 mm plates. The worm drive is self-locking as long as its friction coefficient stays above about 0.13, so the jaws keep their grip when the motor stops.', '',
      '**The motor setting.** The PETG Version had to limit the motor to 2.2 kg·cm, because its printed worm\'s D-bore would crush on the motor shaft at 2.26 kg·cm. An aluminium worm\'s D-bore would only start to yield at about 17 kg·cm, so here the motor pushes until it stalls, at **3.0 kg·cm**. '
      'Through the worm (taken with a friction coefficient of 0.25, efficiency %.2f, as in the PETG Version) that gives 1285 N·mm on each worm wheel and pushes the worm along its axis with 198 N.' % eta(0.25), '',
      '**The pads.** TPU cannot be printed onto aluminium, so each pad is a part of its own: it slides over the tip of the jaw\'s finger like a glove and is glued on. Its working part has the same 11 cells behind a 1.6 mm skin as the PETG Version\'s pad, '
      'but it also covers the finger\'s top and bottom faces with 2 mm flanges, so it is 13 mm tall instead of 9 mm, and it is glued over 1941 mm² (the printed bond covered 953 mm²).', '',
      '**The loads.** The PETG Version\'s three containers, held from the side with the gripper horizontal and its front plate up, so the weight pulls across the plates:', '',
      '| Load | Shape | Mass | Jaw opening |', '|---|---|---:|---:|',
      '| US 12 oz can, 355 mL | round, Ø66.1 mm | 0.394 kg | 66 mm |',
      '| Marasca olive-oil bottle, 1 L | square, 74.5 mm, corners R 13 mm | 1.495 kg | 74.5 mm |',
      '| Chartreuse bottle, 70 cl | round, Ø82 mm | 1.350 kg | 82 mm |', '',
      '**How it was solved.**', '',
      '- Fifteen aluminium parts were meshed with quadratic tetrahedra and solved one by one, each with the joint forces of the part before it: jaws, links, gear arms, worm wheels, worm and frame plates.',
      '- Each jaw and its pad were meshed together as one part with two materials, joined where they are glued.',
      '- The pad\'s contact with the container was solved on the pad\'s section, with the jaw angle as an unknown. The jaws close past first touch until the squeezed pads push back with the motor\'s grip force.',
      '- All materials are linear elastic: aluminium E = 68 900 MPa (yield 276 MPa); TPU 95A E = 26 MPa, 85A 12 MPa and 60A 3.61 MPa. The pads\' friction coefficient is taken as **0.5**, a typical value for TPU on dry glass or aluminium, assumed, not measured.', '',
      '![The gripper holding the three containers, stress colours](Results_Aluminum_pictures/04_gripper_holding_three_containers.png)', '',
      '**Figure 1.** The gripper holding the can, the olive-oil bottle and the Chartreuse bottle from the side, with TPU %s pads. Colour is von Mises stress in the aluminium parts. The shapes are drawn many times larger than the deformation, which is tiny in aluminium (the factor is in the colour key). The front frame plate is hidden so that the links, arms and wheels can be seen.' % MAIN, '']
# ---------------------------------------------------------------- 2. grades
yesno = lambda g: ' / '.join(('yes' if N[g][c]['mu'] <= 0.5 else ('just no' if N[g][c]['mu'] <= 0.53 else 'no')) for c in CASES)
L += ['## 2. TPU pad grades 95A, 85A and 60A compared', '',
      'The same gripper, motor setting and loads were solved three times, once for each pad grade.', '',
      '![Key numbers for the three pad grades](Results_Aluminum_pictures/01_grade_comparison.png)', '',
      '**Figure 2.** The key numbers for each pad grade and container.', '',
      '- **a, b, c:** how far the pad squeezes, how long the contact is and how high the contact pressure gets.',
      '- **d:** the largest compressive strain in the pad. The dashed line, at about 20 %, is roughly where a linear model stops describing TPU well.',
      '- **e:** the friction coefficient the pads need to hold the container. The dashed line is the 0.5 assumed for TPU: above it, the container slips.',
      '- **f:** the largest shear stress the pad passes to the jaw across the glue line.', '',
      'Each cell below gives can / olive-oil bottle / Chartreuse:', '',
      '| | TPU 95A | TPU 85A | TPU 60A |', '|---|---|---|---|',
      '| TPU modulus E (MPa) | 26 | 12 | 3.61 |',
      '| grip per jaw (N) | %s |' % ' | '.join(trio(g, 'grip', 1) for g in G3),
      '| friction coefficient needed | %s |' % ' | '.join(trio(g, 'mu', 2, bold_over=0.5) for g in G3),
      '| holds at a friction coefficient of 0.5? | %s |' % ' | '.join(yesno(g) for g in G3),
      '| jaws close past first touch (°) | %s |' % ' | '.join(trio(g, 'closing', 2) for g in G3),
      '| pad squeeze at mid-height (mm) | %s |' % ' | '.join(trio(g, 'sq_mid', 2) for g in G3),
      '| contact length along the pad (mm) | %s |' % ' | '.join(trio(g, 'contact_len', 1) for g in G3),
      '| peak contact pressure (MPa) | %s |' % ' | '.join(trio(g, 'peak_p', 2) for g in G3),
      '| largest compressive strain in the pad (%%) | %s |' % ' | '.join(trio(g, 'tpu_e3', 0) for g in G3),
      '| pressure at the pad\'s top edge, above the mean (%%) | %s |' % ' | '.join(' / '.join('%.0f' % (100 * N[g][c]['a']) for c in CASES) for g in G3),
      '| glue line: largest tension (MPa) | %s |' % ' | '.join(trio(g, 'bond_t', 2) for g in G3),
      '| glue line: largest shear (MPa) | %s |' % ' | '.join(trio(g, 'bond_s', 2) for g in G3),
      '| jaw: peak von Mises (MPa) | %s |' % ' | '.join(trio(g, 'jaw_vm', 1) for g in G3),
      '| links: peak von Mises (MPa) | %s |' % ' | '.join(' / '.join(f(AP[g][c]['links'][0], 1) for c in CASES) for g in G3), '',
      '![The squeezed pad sections for the three grades, at true scale](Results_Aluminum_pictures/02_pad_sections_three_grades.png)', '',
      '**Figure 3.** A section through each pad, squeezed by each container, at true scale. Nothing is magnified.', '',
      '- Colour: compressive strain in the TPU, on one scale for all nine panels.',
      '- Blue: the container\'s outline. Grey dashes: the pad before it is squeezed.',
      '- The olive-oil bottle is square: its rounded corner presses on the end of the pad nearest the gripper\'s palm (the left edge of the middle row).', '',
      '![Pad squeeze along the pad in 3D, three grades](Results_Aluminum_pictures/03_pad_squeeze_3d_three_grades.png)', '',
      '**Figure 4.** How far each pad squeezes along its length, at mid-height, from the 3D model of the jaw with its glued pad.', '']
sq = {g: [N[g][c]['sq_mid'] for c in CASES] for g in G3}
ln = {g: [N[g][c]['contact_len'] / N['95A'][c]['contact_len'] for c in CASES] for g in G3}
L += ['**What the softer pads change:**', '',
      '1. **Squeeze and contact.** TPU 95A squeezes %s mm, 85A %s mm and 60A %s mm. The contact becomes %s times as long with 85A and %s times with 60A, and the peak pressure drops. The soft pad wraps the container instead of pressing on it at one rib (figure 3).' % (
          rng(sq['95A']), rng(sq['85A']), rng(sq['60A']), rng(ln['85A'], 1), rng(ln['60A'], 1)),
      '2. **Grip.**',
      '   - Softer pads let the jaws close further past first touch. Because the four-bar is not a parallelogram, the pads lean 13 to 19° at these openings, and their push tends to squeeze a container out toward the jaw tips. Closing further makes the pads lean a little less, so less of the friction is spent stopping the container from squeezing out.',
      '   - The olive-oil bottle then needs a friction coefficient of %s and the Chartreuse %s (95A, 85A, 60A); the can needs %s.' % (
          ', '.join(f(N[g][oi]['mu'], 2) for g in G3), ', '.join(f(N[g][ch]['mu'], 2) for g in G3), rng([N[g][ca]['mu'] for g in G3], 2)),
      '   - %s' % ('With the motor at its stall torque every grade holds every container at 0.5; the stiffest pad has the least margin.' if all(allhold.values()) else
                    ' '.join('With %s the %s slips.' % (g, ' and the '.join(NAME[c] for c in slips[g])) for g in G3 if slips[g])),
      '   - Softer TPU may also be grippier, which this analysis does not include.',
      '3. **Strain, and how far to trust the pad numbers.**',
      '   - TPU 95A stays at %s, where a linear model is reliable.' % rng(e3['95A'], 0, ' %'),
      '   - TPU 85A reaches %s%s.' % (rng(e3['85A'], 0, ' %'), ', still a fair guide on the round containers' if min(e3['85A']) < 20 else ''),
      '   - TPU 60A reaches %s, far beyond what a linear model can describe. A real 60A pad stiffens when squeezed hard, and its thin ribs may buckle and let the cells close up, so its squeeze and strain numbers are rough indications only.' % rng(e3['60A'], 0, ' %'),
      '4. **The pads roll less than the PETG Version\'s.** The friction that carries the weight tilts each pad\'s working part downward, so the contact pressure grows toward the pad\'s top edge: by %s %% with 95A, %s %% with 85A and %s %% with 60A (can to bottles). The PETG Version\'s printed pads, without flanges, needed %s %% with 95A.' % (
          rng([100 * N['95A'][c]['a'] for c in CASES], 0), rng([100 * N['85A'][c]['a'] for c in CASES], 0), rng([100 * min(N['60A'][c]['a'], 1) for c in CASES], 0), rng([100 * min(Q['95A'][c]['a'], 1) for c in CASES], 0)),
      '5. **The glue line is lightly loaded with every grade.** Its largest tension is %s MPa (95A, 85A, 60A, oil bottle) and its largest shear %s MPa. The tension peaks where the squeezed working part pushes the flanges off the finger\'s top and bottom faces. TPU 95A itself yields at 8.6 MPa and AzureFilm 85A at 4 MPa.' % (
          ', '.join(f(N[g][oi]['bond_t']) for g in G3), ', '.join(f(N[g][oi]['bond_s']) for g in G3)),
      '6. **The aluminium parts hardly notice the grade.** The motor sets the grip force and the weight sets the load across the plates. The links reach %s MPa with the Chartreuse (95A, 85A, 60A).' % ', '.join(f(AP[g][ch]['links'][0], 1) for g in G3), '',
      '**Which grade?**', '',
      '| Grade | For | Against |', '|---|---|---|',
      '| %sTPU 95A%s | the most predictable: strains near 10 %%, smallest squeeze%s | %s |' % (
          '**' if MAIN == '95A' else '', '**' if MAIN == '95A' else '', '; holds every container' if allhold['95A'] else '',
          'the least friction margin on the oil bottle (%s needed)' % f(N['95A'][oi]['mu'], 2) if allhold['95A'] else 'the %s slips at 0.5' % ' and the '.join(NAME[c] for c in slips['95A'])),
      '| %sTPU 85A%s | more friction margin (oil bottle %s); strains of %s | %s |' % (
          '**' if MAIN == '85A' else '', '**' if MAIN == '85A' else '', f(N['85A'][oi]['mu'], 2), rng(e3['85A'], 0, ' %'),
          'the oil-bottle corner strain is past the linear range' if max(e3['85A']) > 20 else 'larger squeeze than 95A'),
      '| TPU 60A | grips best on paper; gentlest contact | squeezed to %s, far beyond the model; untested |' % rng(e3['60A'], 0, ' %'), '',
      'On these numbers TPU %s is a fair choice. A slip test with real pads ([section 7](#7-limitations-and-simple-tests)) should confirm it.' % MAIN, '']
# ---------------------------------------------------------------- 3. parts
M = MAIN
row = lambda key, i=0, n=1: ' | '.join(f(AP[M][c][key][i], n) for c in CASES)
sfl = ' | '.join('%s / %.0f' % (f(AP[M][c]['links'][0], 1), YIELD / AP[M][c]['links'][0]) for c in CASES)
L += ['## 3. The aluminium parts under different loads', '',
      'This section uses the TPU %s results. With the other two grades every aluminium part\'s peak stress changes by no more than a few per cent, except the jaw\'s sharp-corner peak (section 2).' % M, '',
      '![Peak stresses and displacements of the aluminium parts for the three loads](Results_Aluminum_pictures/05_aluminium_stress_and_deflection_by_load.png)', '',
      '**Figure 5.** The aluminium parts for each load.', '',
      '- **a:** the highest von Mises stress in each part group. Aluminium 6061-T6 yields at 276 MPa, far off this scale.',
      '- **b:** the largest displacement in each part group.',
      '- Bars are for TPU %s pads; the whiskers span the three pad grades.' % M,
      '- The worm is left out: see item 5 below.', '',
      '| Part group | Can (0.39 kg) | Olive-oil bottle (1.50 kg) | Chartreuse (1.35 kg) |', '|---|---:|---:|---:|',
      '| links: von Mises (MPa) / safety factor | %s |' % sfl,
      '| links: max principal (MPa) | %s |' % row('links', 1),
      '| links: displacement at the jaw end (mm) | %s |' % row('links', 2, 3),
      '| frame plates, at their M3 screws: von Mises (MPa) / safety factor | %s |' % ' | '.join('%s / %.0f' % (f(AP[M][c]['plates'][0], 1), YIELD / AP[M][c]['plates'][0]) for c in CASES),
      '| frame plates: displacement (mm) | %s |' % row('plates', 2, 3),
      '| gear arms: von Mises (MPa) | %s |' % row('arms'),
      '| worm wheels: von Mises (MPa) | %s |' % row('wheels'),
      '| jaws: von Mises (MPa) | %s |' % ' | '.join(f(N[M][c]['jaw_vm'], 1) for c in CASES),
      '| jaws: displacement relative to their pins (mm) | %s |' % ' | '.join(f(N[M][c]['disp'], 3) for c in CASES),
      '| worm neck corner: von Mises (MPa) | %s |' % ' | '.join('%.0f' % AP[M][c]['worm'][0] for c in CASES), '',
      'Safety factors are against the 276 MPa yield strength of 6061-T6 (von Mises).', '',
      '**What the loads do:**', '',
      '1. **The links carry the weight across the plates.**',
      '   - Each pad holds half the container\'s weight by friction, along the pad face. The jaw\'s two pins pass that load to the links and gear arms as an out-of-plane couple.',
      '   - The 5 mm links take it in bending: %s MPa von Mises with the Chartreuse, a safety factor of %.0f, with %s mm of deflection at the jaw end (%s mm in the PETG Version).' % (
          f(AP[M][ch]['links'][0], 1), YIELD / AP[M][ch]['links'][0], f(AP[M][ch]['links'][2], 3), f(QP[M][ch]['links'][2], 2)),
      '   - The link stress grows with the weight, not with the grip force, so it is about the same as in the PETG Version (%s MPa max principal there, %s here); aluminium is six times as strong.' % (
          f(QP[M][ch]['links'][1], 1), f(AP[M][ch]['links'][1], 1)),
      '2. **Where an object sits on the pads matters as much as its weight.** The round Chartreuse touches the pad at its centre, 33 mm from its palm end; the square bottle\'s corner touches about %.1f mm from the palm end, close to the jaw\'s pins. So the lighter Chartreuse bends the links more than the heavier olive-oil bottle (%s against %s MPa).' % (
          N[M][oi]['contact_from_palm'], f(AP[M][ch]['links'][0], 1), f(AP[M][oi]['links'][0], 1)),
      '3. **The frame plates** peak where they are screwed to the motor cover: up to %s MPa, a safety factor of %.0f. Each plate was solved on its own, without the other plate, the motor cover and the spacers, so its %s mm deflection is an upper bound.' % (
          f(max(AP[M][c]['plates'][0] for c in CASES), 1), YIELD / max(AP[M][c]['plates'][0] for c in CASES), f(max(AP[M][c]['plates'][2] for c in CASES), 3)),
      '4. **The gear arms and worm wheels** stay below %.0f MPa in every case. The worm-wheel stress is nearly the same for all three loads: the motor\'s torque, not the weight, loads the teeth, and the torque is the same 3.0 kg·cm every time.' % (
          max(max(AP[M][c]['arms'][0], AP[M][c]['wheels'][0]) for c in CASES) + 0.5),
      '5. **The worm\'s neck corner** is the most stressed point of the whole gripper in every case, at about %.0f MPa von Mises.' % (sum(AP[M][c]['worm'][0] for c in CASES) / 3),
      '   - It is the sharp step from the worm\'s Ø4.6 mm root to its Ø8 mm hub. The motor shaft passes both the 294 N·mm stall torque and the worm\'s 198 N axial thrust through it.',
      '   - A sharp corner has no finite peak stress in a model, so the number overstates the real stress; even so it stays below the 276 MPa yield. A fillet would take it out.',
      '6. **The jaws** are lightly stressed, with two hot spots.',
      '   - For the round containers the peak sits on the finger\'s bottom edge right behind the contact, which the pad\'s flange wraps: %s MPa (can) and %s MPa (Chartreuse).' % (f(N[M][ca]['jaw_vm'], 1), f(N[M][ch]['jaw_vm'], 1)),
      '   - The square bottle\'s corner presses the pad\'s end wall against the sharp inner corner where the jaw\'s finger leaves the jaw: %s MPa at its sharpest point and %s MPa a millimetre away (figure 6).' % (f(N[M][oi]['jaw_vm'], 1), f(N[M][oi]['jaw_vm_1mm'], 1)), '',
      '![Stress in the jaw and its glued pad for the three loads](Results_Aluminum_pictures/06_jaw_stress_three_loads.png)', '',
      '**Figure 6.** The right jaw with its glued TPU %s pad, cut just above the jaw\'s bottom face (left) and at mid-height (right), for each container.' % M, '',
      '- Colour: von Mises stress, on separate scales in the jaw (aluminium) and in the pad (TPU).',
      '- The pad face is at the bottom of each panel, and the container (grey dots) presses on it from below.', '']
# ---------------------------------------------------------------- 4. motor
gp = {c: N[M][c]['grip'] / T0 for c in CASES}
L += ['## 4. The N20 motor at different loads', '',
      '### 4.1 From motor torque to grip', '',
      'The motor\'s torque reaches the pads in four steps:', '',
      '1. The N20 turns the worm.',
      '2. The worm turns both worm wheels 26 times slower. Each wheel gets half the motor torque, times the worm\'s efficiency, about 0.34 with the friction coefficient assumed here.',
      '3. The four-bar linkage turns each wheel\'s torque into grip.',
      '4. At the 3.0 kg·cm stall torque, that is 1285 N·mm on each wheel and a 198 N axial push on the worm.', '',
      'How much grip a kilogram-centimetre buys depends on where the container touches the pad. Near the palm end, the linkage gives more grip per unit of torque:', '',
      '| | Can | Olive-oil bottle | Chartreuse |', '|---|---:|---:|---:|',
      '| grip per jaw at the 3.0 kg·cm stall torque, TPU %s (N) | %s |' % (M, ' | '.join(f(N[M][c]['grip'], 1) for c in CASES)),
      '| grip per kg·cm of motor torque (N) | %s |' % ' | '.join(f(gp[c], 1) for c in CASES),
      '| where the container touches the pad | pad centre | its corner, %.1f mm from the palm end | pad centre |' % N[M][oi]['contact_from_palm'], '',
      '### 4.2 Torque needed for each load', '',
      'To hold a container, the friction on each pad must carry two things: half the weight, and the push that would squeeze the container out toward the jaw tips. The grip and the squeeze-out push both grow in proportion to the motor torque; the weight does not. So the torque needed grows in a straight line with the payload\'s mass.', '',
      '![Motor torque needed against payload, for the three container shapes](Results_Aluminum_pictures/07_motor_torque_needed_vs_payload.png)', '',
      '**Figure 7.** The N20 output torque needed to hold a payload of the same shape and size as each container, with a pad friction coefficient of 0.5.', '',
      '- Dots: the real containers.',
      '- Dashed line: the 3.0 kg·cm stall torque. Red dotted line: the PETG Version\'s 2.2 kg·cm limit, for comparison. Grey dotted line: the motor\'s rated (continuous) torque, 0.97 kg·cm.',
      '- Each line is scaled from that case\'s 3.0 kg·cm solution. That ignores the small change in contact point with grip, so it is a first estimate.', '',
      '### 4.3 How the motor behaves', '',
      '![N20 speed and current against torque, with the load cases](Results_Aluminum_pictures/08_n20_motor_curve_operating_points.png)', '',
      '**Figure 8.** Output speed (**a**) and current (**b**) of the 12 V 60 RPM N20 against its output torque, as straight lines between no load and stall.', '',
      '- Coloured bars: the torque each container needs (figure 7), over the three pad grades.',
      '- Motor data: 60 RPM (taken as the no-load speed), 3.0 kg·cm and 0.75 A at stall (robu.in listing), 0.06 A with no load.', '',
      'A grip goes like this:', '',
      '1. **Closing.** With nothing between the jaws, the motor runs at about 60 RPM and draws about 0.06 A. The worm wheels turn at about 14° per second, so the full stroke takes about 5.4 s. From wide open (pad centres 126 mm apart) the pads reach the can after about 4.0 s, the Chartreuse after 3.6 s and the olive-oil bottle after 3.0 s.',
      '2. **Squeezing.** Once the pads touch, the torque rises and the motor slows. It closes the jaws another %s° (TPU %s), which takes a fraction of a second.' % (rng([N[M][c]['closing'] for c in CASES], 1), M),
      '3. **Stalling.** The motor stops when it reaches its stall torque, 3.0 kg·cm, drawing its stall current, about **0.75 A** at 12 V. Nothing in the aluminium build needs a lower limit.',
      '4. **Holding.** The worm is self-locking (with the friction coefficient assumed here), so the jaws keep their grip with the motor switched off. Holding then draws no current. Left on at stall, the motor keeps drawing 0.75 A and heats up: switch it off.', '',
      'Whatever the load, the motor ends at the same 3.0 kg·cm. What changes from load to load is how much of that torque the grip really needs:', '',
      '| | Can | Olive-oil bottle | Chartreuse |', '|---|---:|---:|---:|',
      '| mass (kg) | 0.394 | 1.495 | 1.350 |',
      '| torque needed to hold, 95A / 85A / 60A (kg·cm) | %s |' % ' | '.join(' / '.join(('**%s**' if Tneed[g][c] > TS else '%s') % f(Tneed[g][c]) for g in G3) for c in CASES),
      '| current at that torque, 95A / 85A / 60A (A) | %s |' % ' | '.join(' / '.join(f(cur(min(Tneed[g][c], TS))) for g in G3) for c in CASES),
      '| speed at that torque, TPU %s (RPM) | %s |' % (M, ' | '.join('%.0f' % rpm(min(Tneed[M][c], TS)) for c in CASES)),
      '| heaviest container of this shape held at 3.0 kg·cm, 95A / 85A / 60A (kg) | %s |' % ' | '.join(' / '.join(f(CAP[g][c]) for g in G3) for c in CASES),
      '| time from wide open to touching (s) | 4.0 | 3.0 | 3.6 |', '',
      ('Bold: more than the 3.0 kg·cm the motor can give; that container slips at a friction coefficient of 0.5.' if any(Tneed[g][c] > TS for g in G3 for c in CASES) else
       'Every container needs less than the 3.0 kg·cm stall torque, so every one holds at a friction coefficient of 0.5.'), '',
      '**What this means for the motor:**', '',
      '1. **Light objects use a fraction of the motor.** The can needs about %s kg·cm, less than the motor\'s rated torque. At the stall torque, a can-shaped object could weigh up to about %s kg.' % (
          f(sum(Tneed[g][ca] for g in G3) / 3, 2), rng([CAP[g][ca] for g in G3], 1)),
      '2. **The bottles use most of it.** The olive-oil bottle needs %s kg·cm and the Chartreuse %s kg·cm (95A, 85A, 60A), against the 3.0 kg·cm stall torque: %s.' % (
          ', '.join(f(Tneed[g][oi]) for g in G3), ', '.join(f(Tneed[g][ch]) for g in G3),
          'both hold, with a margin of %s %%' % rng([100 * (TS / max(Tneed[g][oi], Tneed[g][ch]) - 1) for g in G3], 0) if all(Tneed[g][c] <= TS for g in G3 for c in CASES) else 'not every grade holds them'),
      '3. **Stop the motor at stall.** The motor runs on until it stalls on the object, at 0.75 A. Measure the stall current of your motor (it varies from motor to motor), detect the stall (the current jumps, the speed drops) and switch the motor off: the self-locking worm keeps the grip. Or set a current limit a little above what the heaviest object needs.',
      '4. **Keep the worm drive well lubricated, and self-locking.** The worm self-locks while its friction coefficient stays above about 0.13. Greased aluminium on aluminium is about 0.3, which keeps it self-locking and gives %.0f %% less grip than computed here; clean, dry aluminium on aluminium (1.05 to 1.35) would leave only %.0f to %.0f %% of the grip and gall the flanks.' % (
          100 * (1 - eta(0.30) / eta(0.25)), 100 * eta(1.35) / eta(0.25), 100 * eta(1.05) / eta(0.25)), '']
# ---------------------------------------------------------------- 5. PETG vs aluminium
up = {k: max(QP[M][c][k][1] for c in CASES) / PETG_S for k in groups}
ua = {k: max(AP[M][c][k][0] for c in CASES) / YIELD for k in groups}
L += ['## 5. PETG and aluminium compared', '',
      '![PETG and aluminium compared, same pad grade](Results_Aluminum_pictures/09_petg_vs_aluminium.png)', '',
      '**Figure 9.** The two builds with TPU %s pads: grip per jaw (**a**), friction coefficient needed (**b**), and the highest stress over the three loads as a share of the material\'s strength (**c**): PETG max principal stress against its 45 MPa tensile strength, aluminium von Mises stress against its 276 MPa yield.' % M, '',
      'With TPU %s pads, can / olive-oil bottle / Chartreuse:' % M, '',
      '| | PETG Version | Aluminium Version |', '|---|---|---|',
      '| motor torque at the end of the grip (kg·cm) | 2.2 (current limit, printed worm) | 3.0 (stall) |',
      '| grip per jaw (N) | %s | %s |' % (trio(M, 'grip', 1, Q), trio(M, 'grip', 1)),
      '| friction coefficient needed | %s | %s |' % (trio(M, 'mu', 2, Q, 0.5), trio(M, 'mu', 2, None, 0.5)),
      '| pad squeeze at mid-height (mm) | %s | %s |' % (trio(M, 'sq_mid', 2, Q), trio(M, 'sq_mid', 2)),
      '| pressure at the pad\'s top edge, above the mean (%%) | %s | %s |' % (' / '.join('%.0f' % (100 * min(Q[M][c]['a'], 1)) for c in CASES), ' / '.join('%.0f' % (100 * N[M][c]['a']) for c in CASES)),
      '| pad bond: area (mm²), largest tension / shear (MPa) | 953 printed: %s | 1941 glued: %s |' % (
          ' · '.join('%s / %s' % (f(Q[M][c]['bond_t']), f(Q[M][c]['bond_s'])) for c in CASES), ' · '.join('%s / %s' % (f(N[M][c]['bond_t']), f(N[M][c]['bond_s'])) for c in CASES)),
      '| jaw: displacement relative to its pins (mm) | %s | %s |' % (trio(M, 'disp', 2, Q), trio(M, 'disp', 3)),
      '| links: peak stress (MPa) and share of strength | %s (max principal), %.0f %% of 45 MPa | %s (von Mises), %.0f %% of 276 MPa |' % (
          ' / '.join(f(QP[M][c]['links'][1], 1) for c in CASES), 100 * up['links'], ' / '.join(f(AP[M][c]['links'][0], 1) for c in CASES), 100 * ua['links']),
      '| frame plates: peak stress (MPa) and share of strength | %s, %.0f %% | %s, %.0f %% |' % (
          ' / '.join(f(QP[M][c]['plates'][1], 1) for c in CASES), 100 * up['plates'], ' / '.join(f(AP[M][c]['plates'][0], 1) for c in CASES), 100 * ua['plates']),
      '| frame plates: displacement (mm) | %s | %s |' % (' / '.join(f(QP[M][c]['plates'][2], 2) for c in CASES), ' / '.join(f(AP[M][c]['plates'][2], 3) for c in CASES)),
      '| worm neck corner (MPa) | %s | %s |' % (' / '.join('%.0f' % QP[M][c]['worm'][0] for c in CASES), ' / '.join('%.0f' % AP[M][c]['worm'][0] for c in CASES)), '',
      '**What changes:**', '',
      '1. **The aluminium build can use the whole motor.** That is %s times the grip, so the bottles that slipped in the PETG Version hold here.' % rng(grip_r, 2),
      '2. **The structure stops being the limit.** The printed links used %.0f %% of PETG\'s strength, and the printed frame plates %.0f %% right at their screws; the aluminium parts use at most %.0f %% of the aluminium\'s yield. The stresses themselves are of the same order, because the weight, not the grip, bends the fingers.' % (
          100 * up['links'], 100 * up['plates'], 100 * max(ua.values())),
      '3. **It is about 30 times stiffer.** Every part deflects a few hundredths of a millimetre at most.',
      '4. **The pads are glued, not printed on.** The wrap-around pad rolls less under the weight; its glue line sees more tension than the printed bond, but far less than a glue joint can take.',
      '5. **New things to watch:** the worm drive\'s lubrication (aluminium on aluminium), the motor sitting at stall, and the quality of the glue joint.', '']
# ---------------------------------------------------------------- 6. recommendations
L += ['## 6. Recommendations', '',
      '1. **Make the pads in TPU %s**, glue them over their whole inside (flanges included), and confirm the grip with a slip test.%s' % (M, ' Use 60A only after testing real 60A pads.' if M != '60A' else ''),
      '2. **Lubricate the worm drive, or make the worm wheels of bronze or brass.** Dry aluminium on aluminium galls and wastes most of the motor\'s torque; greased, the drive keeps about %.0f %% of the grip computed here and stays self-locking.' % (100 * eta(0.30) / eta(0.25)),
      '3. **Switch the motor off once it stalls on the object**, or limit its current a little above what the heaviest object needs; the self-locking worm holds the grip.',
      '4. **Give the worm\'s neck a fillet** of 0.5 mm or more, and give the worm\'s 198 N axial push a shoulder or bearing so that it does not pass through the neck and into the N20 gearbox.',
      '5. **Round the inner corner at the pad\'s palm end**, about 1 mm in both the jaw and the pad, to remove the jaw\'s hot spot under the square bottle\'s corner and relieve the glue there.',
      '6. **Prepare the glue joint:** degrease and roughen the aluminium, and use a glue made for TPU or rubber on metal (a cyanoacrylate for plastics and rubbers with a primer, or a flexible polyurethane or MS-polymer glue).', '']
# ---------------------------------------------------------------- 7. limitations
L += ['## 7. Limitations and simple tests', '',
      '**Limitations:**', '',
      '- **Materials.** Every material is linear elastic. That is exact for the aluminium parts, which all stay far below yield, fair for TPU 95A, a fair guide for 85A on round containers, and only a rough guide for 60A. Every designed part is taken as 6061-T6; if the worm and wheels are printed instead, the PETG Version\'s 2.2 kg·cm limit applies again.',
      '- **Friction.** The pad friction coefficient of 0.5 and the worm drive\'s 0.25 are assumed. Whether a bottle holds depends on the first, and the grip force itself on the second.',
      '- **Glue.** The pads are taken as perfectly glued over their whole inside. The real joint depends on the glue and the surface preparation, and gaps in it would raise the stresses elsewhere.',
      '- **Motor.** The motor numbers come from shop listings, and the motor is modelled with straight speed and current lines. The torque needed for each load (figure 7) is scaled from the 3.0 kg·cm solutions.',
      '- **Model scope.** The analysis is static at 1 g: no shocks, no fatigue, no gripper self-weight. Joints are idealised, and each frame plate is solved on its own.', '',
      '**Simple tests:**', '',
      '- **Payload test:** add weight to a container until it slips, held from the side. This measures the real pad friction.',
      '- **Grip-force test:** with the motor at stall, measure the force between the pads (a thin load cell). This checks the worm drive\'s efficiency, which sets every load here.',
      '- **Squeeze test:** press a pad against a can with a known force and measure how far it squeezes. This checks the TPU stiffness.',
      '- **Peel test:** glue a pad onto an aluminium strip as in production and pull it off. This checks the glue joint.', '',
      '**Full reports.** Each pad grade has its own full 3D report, with data tables, scripts and a FreeCAD FEM set-up, in [`3D Simulation and Analysis`](3D%20Simulation%20and%20Analysis/README.md):', '',
      '- [TPU 95A](3D%20Simulation%20and%20Analysis/TPU%2095A/README.md)', '- [TPU 85A](3D%20Simulation%20and%20Analysis/TPU%2085A/README.md)', '- [TPU 60A](3D%20Simulation%20and%20Analysis/TPU%2060A/README.md)', '',
      'The ParaView result files are in the separate `Aluminum_Gripper_3D_FEA_ParaView` package, one folder per grade.', '']
# ---------------------------------------------------------------- 8. sources
L += ['## 8. Sources', '',
      '- Aluminium 6061-T6 (ASM data sheet, via Aerospace Specification Metals): yield strength 276 MPa, modulus 68.9 GPa, Poisson\'s ratio 0.33, bearing yield 386 MPa: <https://www.aerospacemetals.com/wp-content/uploads/2023/06/Aluminum-6061-T6-6061-T651.pdf>',
      '- LOCTITE 406 technical data sheet: lap shear strength 12 MPa on etched aluminium (ISO 4587): <https://hydraquip.co.uk/wp-content/uploads/techsheets/Hydraquip_Technical_Data_Sheet_TS67936.pdf>',
      '- Engineering ToolBox, friction coefficients: aluminium on aluminium 1.05 to 1.35 clean and dry, 0.3 lubricated: <https://engineeringtoolbox.com/friction-coefficients-d_778.html>',
      '- N20 12 V 60 RPM gear motor: rated torque 0.97 kg·cm, stall torque 3 kg·cm, stall current 0.75 A ([robu.in](https://robu.in/?p=75037)); no-load current 0.06 A ([TNTE](https://www.tntecomp.com/products/n20-12v-60-rpm-micro-metal-gear-motor)).',
      '- Ultimaker TPU 95A technical data sheet: tensile modulus 26 MPa, yield stress 8.6 MPa (ASTM D638): <https://www.utwente.nl/en/rpl/Data%20sheets/Ultimaker%203/TPU%2095A.pdf>',
      '- AzureFilm Flexible 85A data sheet: tensile modulus 12 MPa, yield stress 4 MPa at 65 % elongation (ASTM D638): <https://azurefilm.com/wp-content/uploads/2023/10/Flexible_85A_TDS-2.pdf>',
      '- 3DXFLEX TPU 85A data sheet: tensile modulus 12 MPa (ASTM D638): <https://cdn.shopify.com/s/files/1/0625/4185/6821/files/3DXFLEX_TPU_85A_TDS_v1.0.pdf>',
      '- Gent\'s relation between Shore A hardness and Young\'s modulus, used for TPU 60A: <https://en.wikipedia.org/wiki/Shore_durometer>', '']
txt = '\n'.join(L)
txt = '\n'.join(ln.replace(' -', ' −') if ln.startswith('|') else ln for ln in txt.split('\n'))
open(OUT, 'w').write(txt)
print('written', OUT, len(L), 'lines')
for c in CASES:
    print(c, 'torque needed', {g: round(Tneed[g][c], 2) for g in G3}, 'capacity', {g: round(CAP[g][c], 2) for g in G3})
