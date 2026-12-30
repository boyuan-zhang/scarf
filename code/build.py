# page.html -> ../index.html. Puts the heading font inside the page: only the characters the page can show in that face.
# Font: LXGW WenKai Light (SIL Open Font License 1.1), kept in ~/Library/Caches/scarf; get it with
#   gh release download -R lxgw/LxgwWenKai -p LXGWWenKai-Light.ttf
import re, base64, hashlib, os, subprocess
here = os.path.dirname(os.path.abspath(__file__)); cache = os.path.expanduser('~/Library/Caches/scarf'); s = open(here + '/page.html', encoding='utf-8').read()
extra = '年月日给爸妈姥爷老公婆女儿宝贝自己小大冬天新生日礼物朋友同事外奶哥弟姐妹红蓝绿白灰黑粉紫黄暖条围巾脖披肩长短的他她你我们家亲爱春秋夏雪花猫狗熊兔星月亮太阳平安喜乐第二三四五六七八九十'
t = ''.join(sorted(set(re.findall(r'[\u4e00-\u9fff，。？！、：；「」（）·….\-+0-9A-Za-z ]', s + extra)))); k = f"{here}/font-{hashlib.md5(('wenkai' + t).encode()).hexdigest()[:8]}.woff2"
if not os.path.exists(k):
    open(cache + '/text.txt', 'w', encoding='utf-8').write(t)
    subprocess.run([cache + '/ft/bin/pyftsubset', cache + '/LXGWWenKai-Light.ttf', '--text-file=' + cache + '/text.txt', '--flavor=woff2', '--layout-features=kern,palt,halt', '--no-hinting', '--desubroutinize', '--output-file=' + k], check=True)
    for f in os.listdir(here):
        if re.fullmatch(r'font-[0-9a-f]{8}\.woff2', f) and f'{here}/{f}' != k: os.remove(f'{here}/{f}')
d = open(k, 'rb').read(); pics = here + '/../photos/'; rows = open(pics + 'rows.json').read() if os.path.exists(pics + 'rows.json') else '{}'; h = hashlib.md5()
for f in sorted(os.listdir(pics)) if os.path.isdir(pics) else []: h.update(f.encode() + open(pics + f, 'rb').read())
out = s.replace('__FONT__', base64.b64encode(d).decode()).replace('__ROWS__', rows.replace(' ', '')).replace('__FLAT__', open(pics + 'flat.json').read() if os.path.exists(pics + 'flat.json') else '{}').replace('__SWATCH__', '1' if os.path.isdir(pics) and sum(f.startswith('swatch-') for f in os.listdir(pics)) == 24 else '0').replace('__TEACH__', open(pics + 'teach.json').read() if os.path.exists(pics + 'teach.json') else '{}').replace('__PV__', h.hexdigest()[:8]); open(here + '/../index.html', 'w', encoding='utf-8').write(out); print(len(t), 'characters, font', len(d) // 1024, 'KB, page', len(out) // 1024, 'KB')
