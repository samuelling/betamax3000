# The morning over Boston: tools/sky/day.c worked out in full, and handed to tools/sky.py.   python3 tools/sky/day.py
import subprocess, numpy as np, cv2, os
os.makedirs('work', exist_ok=True); subprocess.check_call('gcc -O3 -march=native -ffast-math -fopenmp tools/sky/day.c -o work/day -lm && work/day work/day.f32 8192 27 131', shell=True)
a = np.fromfile('work/day.f32', np.float32).reshape(4096, 8192, 3); cv2.imwrite('work/day.hdr', a[..., ::-1]); os.remove('work/day.f32')
subprocess.check_call('python3 tools/sky.py work/day.hdr boston --az 131 --u .5 --lum 1.06 --ground .16,.15,.135 --cap 14 --q 90', shell=True); os.remove('work/day.hdr')
