"""The grand piano of the start screen (../piano.py, Salamander, CC BY 3.0) for the films: chord('Eb2 Bb2 G3', dyn, sec) as it was played, or turned round, so that it grows out of nothing and stops dead where it was struck."""
import os, sys, numpy as np; HERE = os.path.dirname(os.path.abspath(__file__)); T_ = open(HERE+'/../piano.py').read().split('def bar(')[0].replace("RAW = sys.argv[1] if len(sys.argv) > 1 else '/tmp/pno/raw'; OUT = sys.argv[2] if len(sys.argv) > 2 else 'public/a/x/piano.mp3'", "RAW = os.environ.get('PNO', '/tmp/pno/raw'); OUT = ''"); G = {'__name__': 'piano'}; exec(compile(T_, 'piano.py', 'exec'), G)
def chord(notes, dyn=6., sec=5., spread=.012):
    o = np.zeros((int((sec+.4)*48000), 2))
    for i, n in enumerate(notes.split()): x = G['tone'](G['midi'](n), dyn, sec-.6); a = int(i*spread*48000); m = min(len(x), len(o)-a); o[a:a+m] += x[:m]
    return o
