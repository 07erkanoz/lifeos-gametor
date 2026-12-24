package com.gametor.kabuk;

import android.app.Activity;
import android.os.Build;
import android.os.Bundle;
import android.view.*;
import android.webkit.*;
import android.window.OnBackInvokedDispatcher;
import java.io.IOException;
import java.util.HashMap;

/** Oyunu paket içinden, ağ erişimi olmadan çalıştıran hafif WebView kabuğu. */
public class Oyun extends Activity {
  private String KOK; // oyuna özgü köken: kayıtlar buna bağlıdır, sonradan değiştirilmez
  private WebView web;

  @Override protected void onCreate(Bundle b) {
    super.onCreate(b);
    KOK = "https://" + getString(R.string.adres) + "/";
    getWindow().addFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON);
    float hz = 60; for (android.view.Display.Mode m : getWindowManager().getDefaultDisplay().getSupportedModes()) hz = Math.max(hz, m.getRefreshRate()); // ekranın en yüksek hızı; kare sınırı oyunun ayarında
    WindowManager.LayoutParams lp = getWindow().getAttributes(); lp.preferredRefreshRate = hz; getWindow().setAttributes(lp);
    if (0 != (getApplicationInfo().flags & android.content.pm.ApplicationInfo.FLAG_DEBUGGABLE)) WebView.setWebContentsDebuggingEnabled(true);
    web = new WebView(this);
    web.setBackgroundColor(0xff1d1812);
    web.setOverScrollMode(View.OVER_SCROLL_NEVER);
    web.setLayerType(View.LAYER_TYPE_NONE, null);
    WebSettings s = web.getSettings();
    s.setJavaScriptEnabled(true); s.setDomStorageEnabled(true); s.setMediaPlaybackRequiresUserGesture(false); s.setTextZoom(100);
    s.setAllowFileAccess(false); s.setAllowContentAccess(false);
    web.setWebChromeClient(new WebChromeClient() {
      @Override public boolean onConsoleMessage(ConsoleMessage m) { android.util.Log.i("GameTor", m.message()); return true; }
    });
    web.setWebViewClient(new WebViewClient() {
      @Override public boolean shouldOverrideUrlLoading(WebView v, WebResourceRequest r) { return true; }
      @Override public WebResourceResponse shouldInterceptRequest(WebView v, WebResourceRequest r) {
        String u = r.getUrl().toString(); if (!u.startsWith(KOK)) return bos();
        String y = r.getUrl().getPath().substring(1); if (y.isEmpty()) y = "index.html"; if (y.contains("..")) return bos();
        String t = y.endsWith(".html") ? "text/html" : y.endsWith(".js") ? "text/javascript" : y.endsWith(".json") ? "application/json" : "application/octet-stream";
        try { return new WebResourceResponse(t, t.startsWith("text") ? "utf-8" : null, 200, "OK", new HashMap<>(), getAssets().open("www/" + y, android.content.res.AssetManager.ACCESS_STREAMING)); } catch (IOException e) { return bos(); }
      }
      @Override public boolean onRenderProcessGone(WebView v, RenderProcessGoneDetail d) { recreate(); return true; }
    });
    setContentView(web);
    if (Build.VERSION.SDK_INT >= 33) getOnBackInvokedDispatcher().registerOnBackInvokedCallback(OnBackInvokedDispatcher.PRIORITY_DEFAULT, this::geri);
    // Test: adb shell am start -n .../.Oyun -e q "bench=1&q=high"
    String q = getIntent().getStringExtra("q");
    web.loadUrl(KOK + "index.html" + (q == null ? "" : "?" + q));
  }
  private static WebResourceResponse bos() { return new WebResourceResponse("text/plain", "utf-8", 404, "Yok", new HashMap<>(), null); }
  private void geri() { web.evaluateJavascript("window.geri?window.geri():false", v -> { if (!"true".equals(v)) moveTaskToBack(true); }); }
  @Override public void onBackPressed() { geri(); }
  @Override public void onWindowFocusChanged(boolean f) {
    super.onWindowFocusChanged(f); if (!f) return;
    if (Build.VERSION.SDK_INT >= 30) { getWindow().setDecorFitsSystemWindows(false); WindowInsetsController c = getWindow().getInsetsController(); if (c != null) { c.hide(WindowInsets.Type.systemBars()); c.setSystemBarsBehavior(WindowInsetsController.BEHAVIOR_SHOW_TRANSIENT_BARS_BY_SWIPE); } }
    else getWindow().getDecorView().setSystemUiVisibility(View.SYSTEM_UI_FLAG_IMMERSIVE_STICKY | View.SYSTEM_UI_FLAG_FULLSCREEN | View.SYSTEM_UI_FLAG_HIDE_NAVIGATION | View.SYSTEM_UI_FLAG_LAYOUT_STABLE | View.SYSTEM_UI_FLAG_LAYOUT_FULLSCREEN | View.SYSTEM_UI_FLAG_LAYOUT_HIDE_NAVIGATION);
  }
  @Override protected void onPause() { super.onPause(); web.onPause(); }
  @Override protected void onResume() { super.onResume(); web.onResume(); }
  @Override protected void onDestroy() { web.destroy(); super.onDestroy(); }
}
