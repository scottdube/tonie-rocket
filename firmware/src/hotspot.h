// The rocket's own Wi-Fi hotspot, for firmware updates at my grandson's house (no Wi-Fi there).
// Decided 2026-12-19 (docs/firmware-kickoff.md, item 2): on by itself for 10 min after power-up;
// holding the sound switch UP 3 s brings it back for 10 min; never off while a phone is on it;
// WPA2 password, because anyone on it can load firmware.
//
// The password is NOT in this public repo: create firmware/src/hotspot_secrets.h (gitignored):
//   #define HOTSPOT_PASS "at-least-8-characters"
// Keep a copy in a password manager: a rocket whose password is lost can only be updated by USB.
//
// Update from a laptop: join "Rocket-XXXX", then  pio run -e mill-ota -t upload
// or open http://192.168.4.1/ and pick .pio/build/mill/firmware.bin.
// The settings page (mockup: Claude canvas "Rocket settings page mockup") comes later, here.
#pragma once
#include <WiFi.h>
#include <WebServer.h>
#include <DNSServer.h>
#include <Update.h>
#include "rocket_logic.h"

#if __has_include("hotspot_secrets.h")
#include "hotspot_secrets.h"
#else
#error "Create firmware/src/hotspot_secrets.h with  #define HOTSPOT_PASS \"...\"  (8+ characters; see hotspot.h)"
#endif

#ifndef FW_VERSION
#define FW_VERSION "1.0.0-dev"
#endif

namespace net {

rocket::HotspotTimer timer;
WebServer web(80);
DNSServer dns;
bool up = false;
bool updateRejected = false;
bool (*isBusy)() = nullptr;            // true during a launch: no flashing over the clip
String (*statusLine)() = nullptr;      // e.g. "Sound: Quiet"
char ssid[16];

const char PAGE_HEAD[] PROGMEM = R"(<!doctype html><html><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>Rocket</title><style>
body{margin:0;background:#0F1519;color:#EEF2F4;font:16px -apple-system,system-ui,sans-serif}
main{max-width:420px;margin:0 auto;padding:24px 16px}h1{font-size:26px;margin:0 0 6px}
p{color:#A9B6BD;line-height:1.45}section{background:#172127;border-radius:16px;padding:20px;margin:16px 0}
input[type=file]{width:100%;margin:12px 0;color:#EEF2F4}
button{width:100%;height:52px;border:0;border-radius:12px;background:#87CEEB;color:#0F1519;font-size:17px;font-weight:700}
</style></head><body><main><h1>Rocket</h1>)";

String page(const String& body) {
  return String(FPSTR(PAGE_HEAD)) + body + "</main></body></html>";
}

void handleRoot() {
  String s = "<p>Firmware " FW_VERSION ", built " __DATE__ " " __TIME__ ".";
  if (statusLine) s += "<br>" + statusLine();
  s += "</p><section><form method=post action=/update enctype=multipart/form-data>"
       "<label for=f>Update firmware (firmware.bin)</label><input id=f type=file name=firmware accept=.bin>"
       "<button>Upload and restart</button></form></section>"
       "<p>This Wi-Fi turns off 10 minutes after the last phone leaves. To bring it back, hold the "
       "sound switch up for 3 seconds.</p>";
  web.send(200, "text/html", page(s));
}

void handleUpdateDone() {
  bool ok = !updateRejected && !Update.hasError();
  web.send(ok ? 200 : 500, "text/html",
           page(ok ? "<p>Updated. The rocket restarts now.</p>"
                   : updateRejected ? "<p>Not now: a launch is running. Try again when it ends.</p>"
                                    : "<p>Update failed: " + String(Update.errorString()) + "</p>"));
  if (ok) { delay(500); ESP.restart(); }
}

void handleUpload() {
  HTTPUpload& u = web.upload();
  if (u.status == UPLOAD_FILE_START) {
    updateRejected = isBusy && isBusy();
    if (!updateRejected) Update.begin(UPDATE_SIZE_UNKNOWN);
    Serial.printf("update: %s%s\n", u.filename.c_str(), updateRejected ? " REJECTED (launch running)" : "");
  } else if (u.status == UPLOAD_FILE_WRITE && !updateRejected) {
    Update.write(u.buf, u.currentSize);
  } else if (u.status == UPLOAD_FILE_END && !updateRejected) {
    Update.end(true);
    Serial.printf("update: %u bytes, %s\n", u.totalSize, Update.hasError() ? Update.errorString() : "ok");
  }
}

void start() {
  uint8_t mac[6];
  WiFi.macAddress(mac);
  snprintf(ssid, sizeof ssid, "Rocket-%02X%02X", mac[4], mac[5]);
  WiFi.mode(WIFI_AP);
  WiFi.softAP(ssid, HOTSPOT_PASS);
  dns.start(53, "*", WiFi.softAPIP());   // captive portal: every name answers with the rocket
  web.on("/", HTTP_GET, handleRoot);
  web.on("/update", HTTP_POST, handleUpdateDone, handleUpload);
  web.onNotFound([] {                     // phones probing for a captive portal land on the page
    web.sendHeader("Location", "http://" + WiFi.softAPIP().toString() + "/", true);
    web.send(302, "text/plain", "");
  });
  web.begin();
  up = true;
  Serial.printf("hotspot %s up at %s\n", ssid, WiFi.softAPIP().toString().c_str());
}

void stop() {
  web.stop();
  dns.stop();
  WiFi.softAPdisconnect(true);
  WiFi.mode(WIFI_OFF);
  up = false;
  Serial.println("hotspot off");
}

void begin(uint32_t now) { timer.begin(now); }
void request(uint32_t now) { timer.request(now); }

void loop(uint32_t now) {
  bool want = timer.tick(now, up ? WiFi.softAPgetStationNum() : 0);
  if (want && !up) start();
  else if (!want && up) stop();
  if (up) {
    dns.processNextRequest();
    web.handleClient();
  }
}

}  // namespace net
