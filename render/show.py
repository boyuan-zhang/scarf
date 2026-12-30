# Colours every finished render and saves it as an ordinary picture to look at.   python show.py <folder with npz> <folder for the pictures>
import sys, os, glob, subprocess
src, dst = sys.argv[1:3]; os.makedirs(dst, exist_ok=True); here = os.path.dirname(os.path.abspath(__file__))
ROOM = dict(fold='叠好', rail='挂起来', neck='围上', gift='礼盒'); NAME = dict(garter='起伏针', rib1='单罗纹', rib2='双罗纹', cable='麻花', brioche='元宝针', check='棋盘格', twill='斜罗纹', seed='桂花针', moss2='双桂花针', rib3='宽罗纹', mesh='网眼', stock='平针')
LOOK = dict(rib2=('#5f1f2d,#e8d9a8', 'thin', 26), cable=('#f0e9db', 'even', 20), rib1=('#b88c5e,#f0e9db,#22262b', 'thin', 24), garter=('#a9c9da,#f0e9db', 'even', 20), stock=('#1f2f4d,#f0e9db', 'even', 8), brioche=('#8a9a7b', 'even', 20), twill=('#c98a8f,#6e2c2f,#f0e9db', 'thin', 24), check=('#7fb9c4,#f0e9db,#4a3228', 'thin', 24), seed=('#b9b4aa,#a11f30', 'ends', 12), moss2=('#2f4a3a,#c9b6d2', 'thin', 22), rib3=('#4a3228,#a8c4d4', 'even', 26), mesh=('#e3a9b0,#e8d9a8', 'even', 16))
for f in sorted(glob.glob(src + '/*.npz')):
    n = os.path.basename(f)[:-4]
    if '_' in n: continue
    scene, pat = n.split('-')
    if scene == 'room' or '.part' in n: continue
    out = f'{dst}/{ROOM[scene]}-{NAME[pat]}.jpg'; room = f'{src}/room-{scene}.npz'
    if not os.path.exists(room) or (os.path.exists(out) and os.path.getmtime(out) > os.path.getmtime(f)): continue
    c, style, w = LOOK[pat]; subprocess.run([sys.executable, here + '/dye.py', f, room, out, c, style, str(w)], check=True, stdout=subprocess.DEVNULL); print(os.path.basename(out), flush=True)
