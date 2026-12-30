# 啊...还要织么？

织围巾用的手机小网页：挑花样和颜色，织一行点一下，帮着记行数。网址：https://boyuan-zhang.github.io/scarf/

| 文件夹 | 里面是什么 |
|---|---|
| 最外面这一层 | 网站本身：`index.html`（由 `code/page.html` 生成，别直接改）、图标、离线用的 `sw.js` |
| `code/` | 网页源码 `page.html`，生成、检查、发布用的脚本 |
| `photos/` | 网页里用的实物图 |
| `渲染图/` | 出好的大图：4 种场景 × 12 种花样，还有「教程」「对照」两个文件夹；只放在 Dropbox，不上传 |
| `render/` | 画实物图的三维代码（Blender），每一针都是真的毛线模型 |

改完 `code/page.html`，运行 `code/publish.sh "改了什么"`：自动生成网页，在谷歌和苹果两种浏览器内核里检查，再推到 GitHub 上线。检查没过就不会发布。

## 以后要改图

`render/` 里，`shot.py` 出成品照，`swatches.py` 出正反面对照图，`flat.py` 出织的那一屏用的织片，`steps.py`、`steps_ends.py`、`steps_finish.py` 出教程图，`steps_rows.py` 出每种花样织到一半的样子。网眼的线怎么走是 `cell.py` 算出来的，结果在 `cell.json`。出完图，`pack.py`、`pack_hands.py`、`pack_steps.py` 把它们压小放进 `photos/`，`show.py`、`export.py` 往 `渲染图/` 里放一份普通图片。显卡一次只跑一个。

织法写在 `code/page.html` 的 `PAT` 里。改了织法，要保住已经织了一半的围巾：旧规矩放进 `OLD`，围巾上的 `v` 记着它用哪一套。`code/stitches.mjs` 会照着写的织法一行行织一遍，看和图对不对得上。
