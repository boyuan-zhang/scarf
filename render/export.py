# Ordinary copies of the lesson pictures and the close views, with plain names, for looking at outside the page.   python export.py <folder>
import sys, os, re, glob
from PIL import Image
src = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'photos', ''); dst = sys.argv[1]
STEP = dict(knit='下针', purl='上针', cable='扭麻花', yo='空加针', k2tog='并针', slip='挂线挑针', knot='打活结', cast='起针', bind='收针', brk='元宝针并针', vee='认下针', bump='认上针', weave='藏线头', fringe='加流苏', move='挪线')
PAT = dict(garter='起伏针', rib1='单罗纹', rib2='双罗纹', cable='麻花', brioche='元宝针', check='棋盘格', twill='斜罗纹', seed='桂花针', moss2='双桂花针', rib3='宽罗纹', mesh='网眼', stock='平针'); SIDE = dict(front='正面', back='反面'); n = 0
for k in PAT: STEP['row_' + k] = '一行一行织-' + PAT[k]
for f in glob.glob(src + 'teach-*.webp') + glob.glob(src + 'swatch-*.webp'):
    a = re.fullmatch(r'(teach|swatch)-(\w+)-(\w+)\.webp', os.path.basename(f)); out = f"{dst}/教程/{STEP[a[2]]}-{a[3]}.jpg" if a[1] == 'teach' else f"{dst}/对照/{PAT[a[2]]}-{SIDE[a[3]]}.jpg"
    if os.path.exists(out) and os.path.getmtime(out) > os.path.getmtime(f): continue
    os.makedirs(os.path.dirname(out), exist_ok=True); Image.open(f).convert('RGB').save(out, quality=93); n += 1
print(n, 'pictures written')
