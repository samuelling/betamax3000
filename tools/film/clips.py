"""clips.py <where the shots are>: the close-ups that were not taken in the game (clips/*.mp4), as frames beside the others. The Sunday: the two of them at the water, her laugh, the wave over the writing. The Rounds: Captain Doane
at the board, Caleb at the top of the stairs. Before every chapter: Nell at her deck, and her hand with the tape.
Each began as a frame of the game that a picture model turned into a photograph (the hand as words alone); a video model made four seconds of it (GPT Image and Seedance, by way of ElevenLabs). The wave keeps still for too short a while to be read, so its beginning is stretched."""
import sys, os, glob, shutil, subprocess
BASE = sys.argv[1]; OUT, HERE = BASE+'/sunday', os.path.dirname(os.path.abspath(__file__))+'/clips'; BIG = 'scale=1280:720:flags=lanczos'
def frames(clip, where, vf): shutil.rmtree(where, ignore_errors=True); os.makedirs(where); subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', f'{HERE}/{clip}.mp4', '-vf', vf, '-q:v', '2', '-start_number', '0', f'{where}/%04d.jpg'], check=True); return sorted(glob.glob(where+'/*.jpg'))
for n in ('walk', 'close'): print(n, len(frames(n, f'{OUT}/r_{n}', BIG)))
for n, w in (('doane', 'rounds'), ('caleb', 'rounds'), ('nell', 'deck'), ('hand', 'deck')): print(n, len(frames(n, f'{BASE}/{w}/r_{n}', BIG)))
slow = frames('wave', f'{OUT}/_slow', f'trim=start_frame=0:end_frame=36,setpts=2.6*(PTS-STARTPTS),minterpolate=fps=24:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1:scd=none,{BIG}'); fast = frames('wave', f'{OUT}/_fast', BIG)
L = [slow[0]]*14+slow[1:78]+fast[30:]; D = f'{OUT}/r_wave'; shutil.rmtree(D, ignore_errors=True); os.makedirs(D)
for i, f in enumerate(L): shutil.copy(f, f'{D}/{i:04d}.jpg')
for d in ('_slow', '_fast'): shutil.rmtree(f'{OUT}/{d}')
print('wave', len(L))
