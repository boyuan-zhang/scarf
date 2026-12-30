# The finished lesson pictures -> photos/teach-<name>-<n>.webp and their arrows -> photos/teach.json
#   python pack_steps.py <folder with <name><n>.png> [arrows only: --arrows]
import sys, os, json; IN = sys.argv[1]; sys.argv = ['x', 'none']; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import steps as S, steps_ends as E, steps_finish as F, steps_rows as G
from PIL import Image
dst = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'photos', ''); jf = dst + 'teach.json'; J = json.load(open(jf)) if os.path.exists(jf) else {}
OWN = {'slip-1', 'cast-2', 'bind-2', 'cable-4', 'weave-1'}          # an arrow normally points on to the next picture; these belong to their own
for (n, i) in S.STEPS:
    f = f'{IN}/{n}{i}.png'
    if not os.path.exists(f): continue
    im = Image.open(f).convert('RGB'); assert im.size == (1080, 900), (f, im.size); s = S.STEPS[(n, i)](); S.use(s); im.save(dst + f'teach-{n}-{i}.webp', 'WEBP', quality=80, method=6); k = f'{n}-{i}'; J[k] = dict(size=[1080, 900], arrow=[S.frac(p) for p in s['arrow']] if s.get('arrow') else None, note=S.frac(s['note']) if s.get('note') else None)
    if k in OWN: J[k]['own'] = 1
    print(k, os.path.getsize(dst + f'teach-{k}.webp') // 1024, 'KB')
json.dump(J, open(jf, 'w'), separators=(',', ':')); print(len(J), 'pictures')
