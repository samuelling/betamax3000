"""Lines for the later tapes, spoken the same way as the first (tools/voices.py). usage: voices2.py <dir with the kokoro files> [tape ...] -> sounds/vo_*.mp3"""
import sys, os
S = open('tools/voices.py').read(); exec(S[:S.index('\nRADIO =')])
R, A, B = 'radio', ('am_fenrir', 1.16, 1.045), ('am_michael', 1.14, 1.0); C, D = ('am_onyx', 1.12, 1.05), ('am_adam', 1.14, 1.05)
LINES = {
 'sandwich': [(R, 'Sandwich, this is Osprey Six, two minutes out.'), (R, "Six is hit. We're going in. We're going in."), (R, 'Two more birds inbound to the meadow. Hold on, Sandwich.'), (R, 'Osprey Two and Three, one minute. Pop smoke.'), (R, 'Three is up. Two is up. God help the rest.'),
  (B, 'Bird down in the pines! Everybody south of the road, now!'), (B, 'Back over the road! Get behind the north wall!'), (B, "They're shooting at the steeple. There's nobody up there!"), (B, 'Off the porch! Get off the porch!'), (B, 'Fall back! Church yard and the green! Move, move!'), (B, 'To the meadow! Birds are coming back for us!'),
  (A, 'Wall is blown! Go through the gap, go!'), (A, 'There goes the barn. Keep moving!'), (A, 'Armor on 6A, coming from the east!', 'Armor on six A, coming from the east!'), (A, 'Making a hole in the churchyard wall! Fire in the hole!'), (A, 'Go, go! Get on! Do not stop shooting!')],
}
want = sys.argv[2:] or list(LINES)
for k in want:
    for l in LINES[k]:
        v, text = l[0], l[1]; sp = l[2] if len(l) > 2 else text; n = 'vo_' + key(text)
        if os.path.exists(f'sounds/{n}.mp3') and '--force' not in sys.argv: continue
        if v == R: save(n, radio(say(sp, 'am_michael', 1.12)), .16)
        else: save(n, shout(say(sp, *v)), .19)
        print(n)
