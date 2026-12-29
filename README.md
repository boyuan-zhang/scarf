# 啊...还要织么？

织围巾用的手机小网页：挑花样和颜色，织一行点一下，帮着记行数。网址：https://boyuan-zhang.github.io/scarf/

| 文件夹 | 里面是什么 |
|---|---|
| 最外面这一层 | 网站本身：`index.html`（由 `code/page.html` 生成，别直接改）、图标、离线用的 `sw.js` |
| `code/` | 网页源码 `page.html`，生成、检查、发布用的脚本 |
| `photos/` | 网页里用的实物图 |
| `渲染图/` | 出好的大图，4 种场景 × 12 种花样；只放在 Dropbox，不上传 |
| `render/` | 画实物图的三维代码（Blender），每一针都是真的毛线模型 |

改完 `code/page.html`，运行 `code/publish.sh "改了什么"`：自动生成网页，在谷歌和苹果两种浏览器内核里检查，再推到 GitHub 上线。检查没过就不会发布。
