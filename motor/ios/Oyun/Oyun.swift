import SwiftUI
import WebKit

@main struct OyunApp: App { var body: some Scene { WindowGroup { OyunView().ignoresSafeArea().persistentSystemOverlays(.hidden).statusBarHidden() } } }

/// www klasörünü oyun:// kökeninden, ağ kullanmadan sunar
final class Sunucu: NSObject, WKURLSchemeHandler {
  let kok = Bundle.main.resourceURL!.appendingPathComponent("www").standardizedFileURL
  func webView(_ w: WKWebView, start t: any WKURLSchemeTask) {
    let u = t.request.url!, y = u.path.isEmpty || u.path == "/" ? "/index.html" : u.path, f = kok.appendingPathComponent(String(y.dropFirst())).standardizedFileURL
    guard f.path.hasPrefix(kok.path + "/"), let d = try? Data(contentsOf: f, options: .mappedIfSafe) else { t.didReceive(HTTPURLResponse(url: u, statusCode: 404, httpVersion: nil, headerFields: nil)!); t.didFinish(); return }
    let m = ["html": "text/html; charset=utf-8", "js": "text/javascript", "json": "application/json"][f.pathExtension] ?? "application/octet-stream"
    t.didReceive(HTTPURLResponse(url: u, statusCode: 200, httpVersion: nil, headerFields: ["Content-Type": m, "Content-Length": "\(d.count)"])!); t.didReceive(d); t.didFinish()
  }
  func webView(_ w: WKWebView, stop t: any WKURLSchemeTask) {}
}
struct OyunView: UIViewRepresentable {
  func makeUIView(context: Context) -> WKWebView {
    let c = WKWebViewConfiguration(); c.setURLSchemeHandler(Sunucu(), forURLScheme: "oyun"); c.allowsInlineMediaPlayback = true; c.mediaTypesRequiringUserActionForPlayback = []
    let w = WKWebView(frame: .zero, configuration: c); w.isOpaque = false; w.backgroundColor = .black; w.scrollView.isScrollEnabled = false; w.scrollView.contentInsetAdjustmentBehavior = .never
    UIApplication.shared.isIdleTimerDisabled = true; w.load(URLRequest(url: URL(string: "oyun://\(Bundle.main.object(forInfoDictionaryKey: "GameTorAdres") as! String)/index.html")!)); return w
  }
  func updateUIView(_ w: WKWebView, context: Context) {}
}
