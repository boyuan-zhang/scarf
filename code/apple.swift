// Draws the page with Apple's own engine at iPhone size. snap <url> <prefix> <width> <height> <light|dark>
import Cocoa
import WebKit
let a = CommandLine.arguments, W = Double(a[3])!, H = Double(a[4])!
let app = NSApplication.shared; app.setActivationPolicy(.accessory)
class D: NSObject, WKNavigationDelegate {
  var w: NSWindow!, v: WKWebView!
  let steps: [(String, String, Double)] = [
    ("1cover", "''", 2.0),
    ("2studio", "document.querySelector('[data-mode=new]').click();''", 1.6),
    ("3start", "document.getElementById('go').click();''", 1.2),
    ("4knit", "S.done=58;save();paint();''", 0.9),
    ("5fin", "S.target=S.done;save();show('fin');''", 1.8),
    ("6home", "BOX={at:0,list:[{...S,done:40,target:480,born:1},{...S,pat:'rib2',born:2,name:'给爸爸的'},{...S,pat:'garter',born:3},{...S,pat:'seed',born:4}]};S=BOX.list[0];show('cover');(()=>[...document.querySelectorAll('.foot>*,.foot .two>*')].some(e=>e.getBoundingClientRect().right>innerWidth+1)?'OVERLAP':'')()", 1.6),
    ("7end", "S={...S,done:480,target:480,gs:27,gr:30};save();show('fin');learn('收针',true);''", 1.6),
    ("8card", "S.end=Date.now();S.name='给妈妈的';save();show('fin');gallery(S);''", 3.4),
    ("9own", "(()=>{const f=document.querySelectorAll('#reel figure'),bad=f.length!==5||document.querySelector('#reel img').naturalHeight!==1920;open('new');tab='pat';tabs();pane();document.querySelector('.own').click();return bad?'OVERLAP the card was not drawn':''})()", 1.0)]
  func start() {
    let c = WKWebViewConfiguration(); c.websiteDataStore = .nonPersistent()
    v = WKWebView(frame: NSRect(x: 0, y: 0, width: W, height: H), configuration: c); v.navigationDelegate = self
    v.customUserAgent = "Mozilla/5.0 (iPhone; CPU iPhone OS 18_6 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/18.6 Mobile/15E148 Safari/604.1"
    w = NSWindow(contentRect: NSRect(x: 40, y: 40, width: W, height: H), styleMask: [.borderless], backing: .buffered, defer: false)
    w.appearance = NSAppearance(named: a[5] == "dark" ? .darkAqua : .aqua); w.contentView = v; w.alphaValue = 0.01; w.orderBack(nil)
    v.load(URLRequest(url: URL(string: a[1])!))
  }
  func webView(_ v: WKWebView, didFinish n: WKNavigation!) { run(0) }
  func webView(_ v: WKWebView, didFail n: WKNavigation!, withError e: Error) { print("fail", e); exit(1) }
  func run(_ i: Int) {
    if i == steps.count { exit(0) }
    let s = steps[i]
    v.evaluateJavaScript(s.1) { got, e in
      if let t = got as? String, t.contains("OVERLAP") { print(s.0, "OVERLAP") }
      if let e = e { print(s.0, "js", e.localizedDescription) }
      DispatchQueue.main.asyncAfter(deadline: .now() + s.2) {
        self.v.evaluateJavaScript("(()=>{const c=document.querySelector('main:not([hidden]) .stage'),p=document.querySelector('main:not([hidden]) .sheet');return c&&p&&(c.getBoundingClientRect().bottom>p.getBoundingClientRect().top+1||c.firstElementChild.getBoundingClientRect().height>c.getBoundingClientRect().height+1)?'OVERLAP ':''})()+JSON.stringify([...document.querySelectorAll('main:not([hidden]) canvas, main:not([hidden]) .foot, #tray')].filter(e=>e.offsetParent!==null||e.getBoundingClientRect().height).map(e=>{const b=e.getBoundingClientRect();return (e.id||e.className)+' '+[b.x,b.y,b.width,b.height].map(Math.round)+' '+getComputedStyle(e).backgroundColor}))") { r, _ in print(s.0, r ?? "") }
        self.v.takeSnapshot(with: nil) { img, _ in
          if let t = img?.tiffRepresentation, let r = NSBitmapImageRep(data: t), let p = r.representation(using: .png, properties: [:]) { try? p.write(to: URL(fileURLWithPath: "\(a[2])-\(s.0).png")) }
          self.run(i + 1)
        }
      }
    }
  }
}
let d = D(); d.start(); DispatchQueue.main.asyncAfter(deadline: .now() + 40) { print("timeout"); exit(2) }; app.run()
