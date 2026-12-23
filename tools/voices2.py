"""Lines for the later tapes, spoken the same way as the first (tools/voices.py). usage: voices2.py <dir with the kokoro files> [tape ...] -> sounds/vo_*.mp3"""
import sys, os
S = open('tools/voices.py').read(); exec(S[:S.index('\nRADIO =')])
N, P = 'news', 'phone'; R, A, B = 'radio', ('am_fenrir', 1.16, 1.045), ('am_michael', 1.14, 1.0); C, D = ('am_onyx', 1.12, 1.05), ('am_adam', 1.14, 1.05)
LINES = {
 'sandwich': [(R, 'Sandwich, this is Osprey Six, two minutes out.'), (R, "Six is hit. We're going in. We're going in."), (R, 'Two more birds inbound to the meadow. Hold on, Sandwich.'), (R, 'Osprey Two and Three, one minute. Pop smoke.'), (R, 'Three is up. Two is up. God help the rest.'),
  (B, 'Bird down in the pines! Everybody south of the road, now!'), (B, 'Back over the road! Get behind the north wall!'), (B, "They're shooting at the steeple. There's nobody up there!"), (B, 'Off the porch! Get off the porch!'), (B, 'Fall back! Church yard and the green! Move, move!'), (B, 'To the meadow! Birds are coming back for us!'),
  (A, 'Wall is blown! Go through the gap, go!'), (A, 'There goes the barn. Keep moving!'), (A, 'Armor on 6A, coming from the east!', 'Armor on six A, coming from the east!'), (A, 'Making a hole in the churchyard wall! Fire in the hole!'), (A, 'Go, go! Get on! Do not stop shooting!')],
 'ship': [(R, 'Deck watch, bridge. Anything out there?'), (R, 'Rain, sir. And more rain.'), (R, 'Two is hit! Two is going in!'), (R, 'The Bowie is hit! She is burning end to end!'), (R, 'Raider, this is Osprey. One minute. Put a light on the bow.'),
  (A, 'Ropes! Ropes on the fantail! Sound the alarm!'), (A, 'Up, up! Off the boat! This is not a drill!'), (A, 'Fuel on the deck! Stay off the port side!'), (A, 'The gate is gone! She is flooding! Get up top!'), (D, 'She will not come back up. Push them off my bow.'), (D, 'Anybody who can hear me. Forward. Come forward.'),
  (B, 'On the deck! Move off the ropes!'), (B, 'Take yours below. The gate is all the way aft.'), (B, 'Island door! Inside, go!'), (B, 'Down the ladder. Hangar deck.'), (B, 'Charges on the gate. Cover them.'), (B, 'Lit! Get off this deck, get forward!'), (B, 'Up the ramp! Flight deck, forward end!'), (B, 'Everybody back to the bow. Hang on to something.'), (B, 'First seven, go! The rest of you, keep shooting!')],
 'bomb': [(R, 'Four nineteen. Fifty-one degrees in Kenmore Square.'), (R, 'Osprey flight, to anybody in Ashland. Two birds, the north field.'), (R, 'One minute. We are not landing twice.'), (R, 'That is everybody.'),
  (B, "Don't look at it! Get down!"), (B, "Brick! Get behind brick! It's still coming!"), (B, "Who's up? Who's still up?"), (B, 'Back across the common! Church and town hall!'), (B, "Clock's coming down! Move, move!"), (B, 'Behind the town hall! Go! Go!'), (B, 'The field! Everybody to the field!'), (B, 'Is that everybody? Is that everybody?'),
  (A, 'Nobody left to stop us. Straight through, all the way!'), (A, 'Bring up the heavy gun. Put it on that clock.'), (A, 'Off the pumps! Get away from the pumps!')],
 'ash': [(R, 'Lower camp, upper camp. Radio check.'), (R, 'Loud and clear. Nothing out here but the loons.'), (R, 'Ashland, there are no boats. Say again, no boats.'),
  (B, 'Everybody out. Quietly. They have mined the woods.'), (B, 'Down. Nobody moves until I do.'), (B, 'So much for quiet. Go, go, go!'), (B, 'Canoes are in! Off the beach, up into the trees!'), (B, 'Mast is wired! Get out from under it!'), (B, 'Not the tents. The big black pillow. Put one in it.'), (B, 'That is a company. Back! Back through the pines!'), (B, 'To the water! Everybody on the sand!'), (B, 'That is all the back there is. Dig in!'),
  (A, 'Mine! Somebody is in the wire! Everybody up!'), (A, 'Lower camp is gone. Hold the fuel! Hold the fuel!'), (A, 'They are burning our gas. Get the company up from the road!'), (A, 'Sun is up. Finish it.')],
 'home': [(N, 'A fine evening on the Cape. Seventy-four degrees, and a light wind from the southwest.'), (N, 'The governor of Texas says the Guard there will answer to Texas, and to nobody else.'), (N, 'The Navy will not say where two of its ships have gone.'), (N, 'Officials in Washington are calling it a misunderstanding.'), (N, 'We will be here all night. Stay with us.'),
  (P, 'Camp Edwards, the duty desk. All leave is cancelled. You report at six tomorrow morning.'), (P, 'Camp Mabry, the duty desk. All leave is cancelled. You report at six tomorrow morning, wherever you are.'), (P, 'I am sorry. I have forty more of these to make tonight.')],
 'port': [(R, 'Harbour to all wharves. Loading at forty percent.'), (R, 'Harbour. I have engines, low, from the west.'), (R, 'Three is hit. Three is on fire. Three is still in the turn.'), (R, 'Harbour is off the air.'),
  (B, 'On me! Get out of that silk and get on me!'), (B, 'North! Through the boxcars, into the stacks!'), (B, 'Get the charges on that elevator! Legs first!'), (B, 'It is lit! Back! It comes down across the road!'), (B, 'Over the rubble! The quay, the quay!'), (B, 'Leave the crane. Burn through the landside legs and leave it.'), (B, 'She is going! Get off the east quay!'), (B, 'Tower is wired! Clear the tracks!'), (B, 'The ship! Everything we have left goes on that ship!'), (B, 'Get back from her! Get back, get back!'),
  (A, 'They are in the rail yard! Off the wharf, into the rail yard!'), (A, 'That is aviation spirit! Get away from the tank car!'), (A, 'Every man at the gate, with me! Push them into the water!')],
}
want = sys.argv[2:] or list(LINES)
for k in want:
    for l in LINES[k]:
        v, text = l[0], l[1]; sp = l[2] if len(l) > 2 else text; n = 'vo_' + key(text)
        if os.path.exists(f'sounds/{n}.mp3') and '--force' not in sys.argv: continue
        if v == R: save(n, radio(say(sp, 'am_michael', 1.12)), .16)
        elif v == N: x = say(sp, 'am_echo', .98); x = comp(bp(x/np.abs(x).max(), 190, 4600, 2), .14, 4); x = np.tanh(x/np.abs(x).max()*1.7); x = x/np.abs(x).max(); x = x + .012*np.sin(2*np.pi*120*np.arange(len(x))/SR) + bp(rs.normal(0, 1, len(x)), 300, 5000)*.008; save(n, x, .12)
        elif v == P: x = say(sp, 'af_sarah', .96); x = comp(bp(x/np.abs(x).max(), 330, 3300, 4), .12, 5); x = np.tanh(x/np.abs(x).max()*2.0); x = x/np.abs(x).max() + bp(rs.normal(0, 1, len(x)), 400, 3000)*.012; save(n, x, .15)
        else: save(n, shout(say(sp, *v)), .19)
        print(n)
