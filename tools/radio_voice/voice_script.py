# -*- coding: utf-8 -*-
"""Copione della voce radio: ogni messaggio e' una sequenza di FRASI INTERE ("gruppi"), ciascuna registrata per intero con tutti i valori
che puo' contenere (numeri, team, mescole...). Le giunture cadono solo fra frasi, dove una pausa e' naturale: dentro una frase la voce non
viene mai tagliata. Un gruppo con dominio di valori piccolo viene registrato per ogni valore ("Tyres at sixty-two percent.")."""
import re

ONES = 'zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen'.split()
TENS = 'x x twenty thirty forty fifty sixty seventy eighty ninety'.split()
def words(n):
    n = int(n)
    if n < 20: return ONES[n]
    if n < 100: t, o = divmod(n, 10); return TENS[t] + ('-' + ONES[o] if o else '')
    if n < 1000:
        h, r = divmod(n, 100); return ONES[h] + ' hundred' + (' and ' + words(r) if r else '')
    th, r = divmod(n, 1000); return words(th) + ' thousand' + ((' and ' + words(r) if r < 100 else ' ' + words(r)) if r else '')
def dec(s):                     # "0.45" -> "point four five", "2.4" -> "two point four", "12" -> "twelve"
    ip, _, fr = s.partition('.')
    out = '' if (fr and int(ip) == 0) else words(int(ip))
    if fr: out = (out + ' ' if out else '') + 'point ' + ' '.join(ONES[int(c)] for c in fr)
    return out

TEAM = {'aston': 'Aston Martin', 'audi': 'Audi', 'williams': 'Williams', 'alpine': 'Alpine', 'mclaren': 'McLaren', 'mercedes': 'Mercedes',
        'rb': 'R B Racing', 'ferrari': 'Ferrari', 'haas': 'Haas', 'redbull': 'Red Bull', 'cadillac': 'Cadillac', 'nobody': 'Nobody'}
CMP = {'S': 'soft', 'M': 'medium', 'H': 'hard'}
WH = ['front left', 'front right', 'rear left', 'rear right']
OTR = {'bat': 'Energy used up.', 'time': 'Time limit.', 'cond': 'Flag or conditions, switched off.'}

def rng(a, b, step=1): return [a + i * step for i in range(int(round((b - a) / step)) + 1)]
def f1(v): return '%.1f' % v
def f2(v): return '%.2f' % v
def lap(n): return '1 lap' if n == 1 else '%d laps' % n

# dominio -> elenco (chiave canonica, forma parlata)
DOM = {
    'pos':   [(str(i), words(i)) for i in range(1, 23)],
    'w':     [(str(i), words(i)) for i in range(55, 101)],
    'pct':   [(str(i), words(i)) for i in range(1, 101)],
    'bat12': [(str(i), words(i)) for i in range(0, 13)],
    'fuel':  [(str(i), words(i)) for i in range(1, 51)],
    'gain':  [(str(i), words(i)) for i in range(1, 31)],
    'pen':   [(str(i), words(i)) for i in (5, 10, 15, 20, 25, 30)],
    'n12':   [(str(i), words(i)) for i in range(1, 3)],
    'sec':   [(str(i), words(i)) for i in range(1, 4)],
    'nl':    [(str(i), words(i) + (' lap' if i == 1 else ' laps')) for i in range(1, 21)],
    'tb':    [(str(i), words(i)) for i in range(880, 1201, 10)],
    'tpu':   [(str(i), words(i)) for i in range(105, 131)],
    'gap':   [(f1(v), dec(f1(v))) for v in rng(0.1, 9.9, 0.1)] + [(str(i), words(i)) for i in range(10, 31)],
    'mrg':   [(f1(v), dec(f1(v))) for v in rng(0.1, 5.0, 0.1)],
    'x':     [(f1(v), dec(f1(v))) for v in rng(0.1, 3.0, 0.1)],
    'fm':    [(f1(v), dec(f1(v))) for v in rng(0.0, 0.6, 0.1)],
    'delta': [(f2(v), dec(f2(v))) for v in rng(0.01, 0.50, 0.01)] + [(f1(v), dec(f1(v))) for v in rng(0.6, 2.0, 0.1)],
    'lt':    [('%d:%02d' % (m, s), '%s minute%s %s' % (words(m), '' if m == 1 else 's', words(s))) for m in (1, 2) for s in range(60)],
    'hh':    [('%02d' % i, dec('0.%02d' % i)) for i in range(100)],
    'team':  list(TEAM.items()),
    'cmp':   list(CMP.items()),
    'wheel': [(str(i), WH[i]) for i in range(4)],
    'why':   [],            # riempito da build_pack (PEN_WHY)
    'otr':   list(OTR.items()),
    'rf':    [('own', 'on your best'), ('pole', 'on pole')],
}
# gruppi: nome -> (testo con {slot}, [(slot, dominio)])
G = {
 'w_tyres':   ('Tyres at {w} percent.', [('w', 'w')]),
 'stop_pos':  ('If we stop now, we rejoin in position {p}.', [('p', 'pos')]),
 'stop_pos2': ('Stopping now would put us in position {p}.', [('p', 'pos')]),
 'about_left':('About {n} left.', [('n', 'nl')]),
 'wheel_hot': ("Warning, we're seeing abnormal temperatures on the {wheel}.", [('wheel', 'wheel')]),
 'pc0':       ('Copy. Box next lap, we will put the {c} tyres on.', [('c', 'cmp')]),
 'pc1':       ('Okay, strategy confirmed: box next lap, {c} tyres.', [('c', 'cmp')]),
 'pd0':       ('{c} tyres on. Clear, clear! Push!', [('c', 'cmp')]),
 'pd1':       ('Pit stop complete, {c} tyres. Go, go, push!', [('c', 'cmp')]),
 'sc0':       ('Safety car: stopping now costs far less. If you want, box now, {c} tyres.', [('c', 'cmp')]),
 'sc_gain':   ('A stop under the safety car is cheap, about {g} seconds less.', [('g', 'gain')]),
 'box_cmp':   ('Box, {c} tyres.', [('c', 'cmp')]),
 'y0':  ('Yellow flag in sector {s}. No overtaking, slow down.', [('s', 'sec')]),
 'y1':  ('Yellow in sector {s}, watch the hazard beside the track.', [('s', 'sec')]),
 'yy0': ('Double yellow in sector {s}! Slow right down, be ready to stop.', [('s', 'sec')]),
 'yy1': ('Double yellow, double yellow! Car stopped on track in sector {s}.', [('s', 'sec')]),
 'pen_s':     ('{s} second penalty.', [('s', 'pen')]),
 'why':       ('{why}.', [('why', 'why')]),
 'serve':     ('Serving the penalty, stay still for {s} seconds.', [('s', 'pen')]),
 'tl0':       ('Track limits, warning {n} of three. Lap deleted, careful.', [('n', 'n12')]),
 'tl1':       ('You are outside the limits, warning {n}. A third one is five seconds.', [('n', 'n12')]),
 'blue0':     ('Blue flag: {t} is lapping you. Let them through.', [('t', 'team')]),
 'blue1':     ('Blue, blue! {t} is coming, move over.', [('t', 'team')]),
 'blueIgn':   ('You ignored the blue flag. Warning {n} of three, let them through!', [('n', 'n12')]),
 'fuelLow0':  ('Fuel is tight: margin {m} laps. Stay on standard or save, no pushing.', [('m', 'fm')]),
 'fuelLow1':  ('Watch the fuel, the margin is {m} laps. Manage it.', [('m', 'fm')]),
 'fuel_less': ('Use {p} percent less, save mode.', [('p', 'fuel')]),
 'bat_low':   ('Battery low at {p} percent. Brake hard and lift to recharge.', [('p', 'bat12')]),
 'bat':       ('Battery at {p} percent.', [('p', 'pct')]),
 'ta':        ('{t} is ahead.', [('t', 'team')]),
 'tb':        ('{t} is behind.', [('t', 'team')]),
 'ta0':       ('Ahead of us, {t}.', [('t', 'team')]),
 'tb0':       ('Behind us, {t}.', [('t', 'team')]),
 'ta2':       ('Gap to {t} ahead.', [('t', 'team')]),
 'tb2':       ('Gap to {t} behind.', [('t', 'team')]),
 'gap':       ('Gap {g} seconds.', [('g', 'gap')]),
 'ot_r':      ('{r}', [('r', 'otr')]),
 'brk':       ('Brakes too hot, {t} degrees.', [('t', 'tb')]),
 'pu':        ('Power unit too hot, {t} degrees.', [('t', 'tpu')]),
 'wing':      ('{p} percent damage.', [('p', 'pct')]),
 'rp0':       ('{t} is in the pits, fitting {c} tyres.', [('t', 'team'), ('c', 'cmp')]),
 'rp1':       ('{t} pits for {c} tyres.', [('t', 'team'), ('c', 'cmp')]),
 'uc_on':     ('Undercut is on against {t}.', [('t', 'team')]),
 'quicker':   ('On new tyres we are quicker than {t}.', [('t', 'team')]),
 'overcut':   ('Overcut is possible, {t} has stopped.', [('t', 'team')]),
 'gain_m':    ('We gain about {m} seconds.', [('m', 'mrg')]),
 'stay_out':  ('Stay out for {n}, we come out ahead.', [('n', 'nl')]),
 'thr0':      ('{t} is behind and can try the undercut.', [('t', 'team')]),
 'x_lap_u':   ('On new tyres he gains about {x} seconds a lap.', [('x', 'x')]),
 'watch':     ('Watch {t}.', [('t', 'team')]),
 'stopped':   ('{t} has stopped!', [('t', 'team')]),
 'cover':     ('Box, box! Cover {t}.', [('t', 'team')]),
 'best_in':   ('Best in {n}.', [('n', 'nl')]),
 'ideal':     ('Ideal within {n}.', [('n', 'nl')]),
 'lap_cost':  ('One more lap costs about {x} seconds.', [('x', 'x')]),
 'closing':   ('{t} is closing.', [('t', 'team')]),
 'morepace':  ('{t} has more pace.', [('t', 'team')]),
 'gaining':   ('Gaining {x} seconds a lap.', [('x', 'x')]),
 'contact':   ('Contact in about {n}.', [('n', 'nl')]),
 'catching':  ('We are catching {t}.', [('t', 'team')]),
 'sector':    ('Sector {n}.', [('n', 'sec')]),
 'sector_good': ('Sector {n} is good.', [('n', 'sec')]),
 'ahead_sec': ('You are ahead in sector {n}.', [('n', 'sec')]),
 'sector_slow': ('Sector {n} is slower.', [('n', 'sec')]),
 'losing_sec': ('We are losing time in sector {n}.', [('n', 'sec')]),
 'up':        ('Up {d}.', [('d', 'delta')]),
 'down':      ('Down {d}.', [('d', 'delta')]),
 'rf':        ('{r}.', [('r', 'rf')]),
 'time':      ('Time, {lt}', [('lt', 'lt')]),
 'hh':        ('{h} seconds.', [('h', 'hh')]),
 'prov':      ('You are P {p}, provisional.', [('p', 'pos')]),
 'for_now':   ('For now P {p}.', [('p', 'pos')]),
 'off_pole':  ('{d} seconds off pole.', [('d', 'delta')]),
 'clear':     ('{d} seconds clear.', [('d', 'delta')]),
 'start_pos': ('We start P {p}.', [('p', 'pos')]),
 'grid_slot': ('Grid slot {p}.', [('p', 'pos')]),
}
# copione: chiave -> [variante -> [voci]]; voce = frase fissa (str) | (gruppo, var1, var2...) | int (pausa in ms)
# le varianti non elencate (senza valori) usano il testo inglese di LINES cosi' com'e', in un solo clip
S = {
 'pitNow':   {0: ['Box, box!', ('w_tyres', 'w'), ('stop_pos', 'p')]},
 'wear':     {0: [('w_tyres', 'w'), ('about_left', 'n'), 'Manage them, we prepare the stop.'], 1: ['Watch the wear.', ('w_tyres', 'w'), ('about_left', 'n')]},
 'wheelHot': {0: [('wheel_hot', 'wheel')]},
 'pitConfirm': {0: [('pc0', 'cmp')], 1: [('pc1', 'cmp')]},
 'pitDone':  {0: [('pd0', 'cmp')], 1: [('pd1', 'cmp')]},
 'scBox':    {0: [('sc0', 'cmp')], 1: [('sc_gain', 'gain'), ('box_cmp', 'cmp')]},
 'yellow':   {0: [('y0', 'sec')], 1: [('y1', 'sec')]},
 'yellow2':  {0: [('yy0', 'sec')], 1: [('yy1', 'sec')]},
 'penalty':  {0: [('pen_s', 's'), ('why', 'why'), 'You can serve it in the pits or it is added to your time.'], 1: [('pen_s', 's'), ('why', 'why')]},
 'penServe': {0: [('serve', 's'), 'Then we change the tyres.']},
 'trackLimits': {0: [('tl0', 'n')], 1: [('tl1', 'n')]},
 'blue':     {0: [('blue0', 'who')], 1: [('blue1', 'who')]},
 'blueIgn':  {0: [('blueIgn', 'n')]},
 'fuelLow':  {0: [('fuelLow0', 'm')], 1: [('fuelLow1', 'm')]},
 'fuelCrit': {0: ['You will not make the finish.', ('fuel_less', 'p')], 1: ['Not enough fuel.', ('fuel_less', 'p')]},
 'batLow':   {0: [('bat_low', 'p')]},
 'otReady':  {0: [('ta', 'who'), ('gap', 'gap'), 'Overtake available.', ('bat', 'p')], 1: [('ta', 'who'), ('gap', 'gap'), 'Overtake is yours to use.']},
 'otEnd':    {0: ['Overtake over.', ('ot_r', 'r'), ('bat', 'p')]},
 'brakeHot': {0: [('brk', 't'), 'Brake earlier and use engine braking.'], 1: [('brk', 't'), 'Watch the brakes, fade risk.']},
 'puHot':    {0: [('pu', 't'), 'We are cutting power. Lift off.'], 1: [('pu', 't'), 'Switch to save.']},
 'wingHit':  {0: ['Contact!', ('wing', 'p'), 'Less front downforce.'], 1: ['You damaged the wing.', ('wing', 'p'), 'Expect understeer.']},
 'wingBig':  {0: ['Wing badly damaged.', ('wing', 'p'), 'Worth stopping: box for a new wing.'], 1: ['Serious wing damage.', ('wing', 'p'), 'Box to change it.']},
 'wingBox':  {0: ['The wing is damaged.', ('wing', 'p'), 'You lose downforce in corners. Box for a new wing.'], 1: ['Shall we change the wing?', ('wing', 'p'), 'You lose time every lap.']},
 'rivalPit': {0: [('rp0', 'rn', 'c'), ('stop_pos', 'p')], 1: [('rp1', 'rn', 'c'), ('stop_pos2', 'p')]},
 'underOk':  {0: [('ta', 'rn'), ('gap', 'g'), ('gain_m', 'm'), 'Consider the undercut.'], 1: [('uc_on', 'rn'), ('gain_m', 'm'), ('stop_pos', 'p')], 2: [('quicker', 'rn'), ('gain_m', 'm')]},
 'overOk':   {0: ['Our tyres are holding.', ('stay_out', 'k'), ('gain_m', 'm')], 1: [('overcut', 'rn'), ('stay_out', 'k'), ('gain_m', 'm')]},
 'threatU':  {0: [('thr0', 'rn'), ('x_lap_u', 'x'), 'Be ready to cover.'], 1: [('watch', 'rn'), ('gap', 'g'), 'If he boxes, we cover.']},
 'coverNow': {0: [('stopped', 'rn'), 'Box now, we still rejoin ahead of him.', ('gap', 'g')], 1: [('cover', 'rn'), 'Another lap and he is past.']},
 'winOpen':  {0: ['Pit window is open.', ('best_in', 'n'), ('lap_cost', 'x')], 1: ['The pit window is open.', ('ideal', 'n'), ('lap_cost', 'x')]},
 'closing':  {0: [('closing', 'rn'), ('gaining', 'x'), ('contact', 'n')], 1: [('morepace', 'rn'), ('gaining', 'x'), ('gap', 'g')], 2: [('watch', 'rn'), ('gaining', 'x'), ('gap', 'g')]},
 'chasing':  {0: [('catching', 'rn'), ('gaining', 'x'), ('gap', 'g')], 1: ['Good pace.', ('ta', 'rn'), ('gaining', 'x')]},
 'gapAhead': {0: [('ta0', 'rn'), ('gap', 'g')], 1: [('ta', 'rn'), ('gap', 'g')], 2: [('ta2', 'rn'), ('gap', 'g')]},
 'gapBehind': {0: [('tb0', 'rn'), ('gap', 'g')], 1: [('tb', 'rn'), ('gap', 'g')], 2: [('tb2', 'rn'), ('gap', 'g')]},
 'qGo':      {0: [('qgo0', 'cmp')], 2: [('qgo2', 'cmp')]},
 'qSecUp':   {0: [('sector', 'n'), ('up', 'w'), ('rf', 'rf')], 1: [('sector_good', 'n'), ('up', 'w'), ('rf', 'rf')], 2: [('ahead_sec', 'n'), ('up', 'w'), ('rf', 'rf')]},
 'qSecDn':   {0: [('sector', 'n'), ('down', 'w'), ('rf', 'rf')], 1: [('sector_slow', 'n'), ('down', 'w'), ('rf', 'rf'), 'Get it back where you can.'], 2: [('losing_sec', 'n'), ('down', 'w'), ('rf', 'rf')]},
 'qLap':     {0: [('time', 'ts'), 40, ('hh', 'ts'), ('prov', 'p'), ('off_pole', 'g')], 1: [('time', 'ts'), 40, ('hh', 'ts'), ('for_now', 'p'), ('off_pole', 'g')]},
 'qPole':    {0: ['Provisional pole!', ('time', 'ts'), 40, ('hh', 'ts'), ('clear', 'g'), 'Brilliant.'], 1: ['You are P one!', ('time', 'ts'), 40, ('hh', 'ts'), ('clear', 'g')]},
 'gridPos':  {0: [('start_pos', 'p'), ('ta', 'rn'), ('tb', 'rb')], 1: [('grid_slot', 'p'), ('ta', 'rn'), ('tb', 'rb')]},
}
G['qgo0'] = ('Flying lap, {c} tyres up to temperature, track clear. Push!', [('c', 'cmp')])
G['qgo2'] = ('Clear track, {c} tyres in the window. Give it all.', [('c', 'cmp')])
