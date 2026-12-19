// The rocket's own Wi-Fi hotspot, for firmware updates at my grandson's house (no Wi-Fi there).
// Decided 2026-12-19 (docs/firmware-kickoff.md, item 2): on by itself for 10 min after power-up;
// holding the sound switch UP 3 s brings it back for 10 min; never off while a phone is on it.
// OPEN network, no password (Scott 2026-12-19, reversing the same day's WPA2 decision). Anyone in
// range while it is up can load firmware; the exposure is the 10 min after power-up or a switch hold.
//
// Update from a laptop: join "Rocket-XXXX", then  pio run -e mill-ota -t upload
// or open http://192.168.4.1/ and pick .pio/build/mill/firmware.bin.
// The settings page itself: settings_page.h; its actions are the Hooks main.cpp fills in.
#pragma once
#include <WiFi.h>
#include <esp_wifi.h>
#include <WebServer.h>
#include <DNSServer.h>
#include <Update.h>
#include "rocket_logic.h"
#include "settings_page.h"

#ifndef FW_VERSION
#define FW_VERSION "1.0.0-dev"
#endif

namespace net {

rocket::HotspotTimer timer;
WebServer web(80);
DNSServer dns;
bool up = false;
bool updateRejected = false;
char ssid[16];

// What the page can do, filled in by main.cpp. stateJson is what every /api call answers with.
struct Hooks {
  bool (*isBusy)() = nullptr;                    // true during a launch: no flashing over the clip
  String (*stateJson)() = nullptr;
  bool (*set)(const char* key, int value) = nullptr;
  void (*save)() = nullptr;
  void (*undo)() = nullptr;                      // also run when the last phone leaves
  void (*defaults)() = nullptr;
  void (*launch)() = nullptr;
  void (*stopLaunch)() = nullptr;
  void (*play)(bool loud) = nullptr;
};
Hooks hooks;

String page(const String& body) {   // plain page for the upload result
  return "<!doctype html><html><head><meta charset=utf-8><meta name=viewport content='width=device-width,initial-scale=1'>"
         "<title>Rocket</title></head><body style='margin:0;background:#0F1519;color:#EEF2F4;font:17px system-ui;"
         "padding:24px 16px'>" + body + "<p><a style='color:#87CEEB' href='/'>Back to the settings</a></p></body></html>";
}

void handleRoot() { web.send_P(200, "text/html", SETTINGS_PAGE); }

void sendState() {
  web.sendHeader("Cache-Control", "no-store");
  web.send(200, "application/json", hooks.stateJson ? hooks.stateJson() : String("{}"));
}

void handleApi() {
  String u = web.uri();
  if (u == "/api/set") {
    if (!hooks.set || !hooks.set(web.arg("k").c_str(), web.arg("v").toInt())) {
      web.send(400, "application/json", "{\"error\":\"unknown setting\"}");
      return;
    }
  } else if (u == "/api/save" && hooks.save) hooks.save();
  else if (u == "/api/undo" && hooks.undo) hooks.undo();
  else if (u == "/api/defaults" && hooks.defaults) hooks.defaults();
  else if (u == "/api/launch" && hooks.launch) hooks.launch();
  else if (u == "/api/stop" && hooks.stopLaunch) hooks.stopLaunch();
  else if (u == "/api/play" && hooks.play) hooks.play(web.arg("which") == "loud");
  sendState();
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
    updateRejected = hooks.isBusy && hooks.isBusy();
    if (!updateRejected) Update.begin(UPDATE_SIZE_UNKNOWN);
    Serial.printf("update: %s%s\n", u.filename.c_str(), updateRejected ? " REJECTED (launch running)" : "");
  } else if (u.status == UPLOAD_FILE_WRITE && !updateRejected) {
    Update.write(u.buf, u.currentSize);
  } else if (u.status == UPLOAD_FILE_END && !updateRejected) {
    Update.end(true);
    Serial.printf("update: %u bytes, %s\n", u.totalSize, Update.hasError() ? Update.errorString() : "ok");
  }
}

// Bench diagnosis: who joined, whether they got an address, how strong they are at the rocket.
void onWifiEvent(arduino_event_id_t e, arduino_event_info_t info) {
  if (e == ARDUINO_EVENT_WIFI_AP_STACONNECTED) {
    const uint8_t* m = info.wifi_ap_staconnected.mac;
    Serial.printf("hotspot: phone joined (..:%02X:%02X)\n", m[4], m[5]);
  } else if (e == ARDUINO_EVENT_WIFI_AP_STADISCONNECTED) {
    const uint8_t* m = info.wifi_ap_stadisconnected.mac;
    Serial.printf("hotspot: phone left (..:%02X:%02X)\n", m[4], m[5]);
  } else if (e == ARDUINO_EVENT_WIFI_AP_STAIPASSIGNED) {
    Serial.printf("hotspot: gave address %s\n", IPAddress(info.wifi_ap_staipassigned.ip.addr).toString().c_str());
  }
}

String stations() {
  wifi_sta_list_t list;
  if (!up || esp_wifi_ap_get_sta_list(&list) != ESP_OK) return up ? "hotspot up" : "hotspot off";
  String s = "hotspot up, " + String(list.num) + " phone(s)";
  for (int i = 0; i < list.num; i++) s += ", " + String(list.sta[i].rssi) + " dBm";
  return s;
}

void start() {
  uint8_t mac[6];
  WiFi.macAddress(mac);
  snprintf(ssid, sizeof ssid, "Rocket-%02X%02X", mac[4], mac[5]);
  static bool hooked = false;
  if (!hooked) { WiFi.onEvent(onWifiEvent); hooked = true; }
  WiFi.mode(WIFI_AP);
  WiFi.softAP(ssid);   // open: no password
  dns.start(53, "*", WiFi.softAPIP());   // captive portal: every name answers with the rocket
  static bool routed = false;             // routes once: start() runs again after every stop()
  if (!routed) {
    routed = true;
    web.on("/", HTTP_GET, handleRoot);
    web.on("/api/state", HTTP_GET, sendState);
    for (const char* a : {"/api/set", "/api/save", "/api/undo", "/api/defaults", "/api/launch", "/api/stop", "/api/play"})
      web.on(a, HTTP_POST, handleApi);
    web.on("/update", HTTP_POST, handleUpdateDone, handleUpload);
    web.onNotFound([] {                   // phones probing for a captive portal land on the page
      web.sendHeader("Location", "http://" + WiFi.softAPIP().toString() + "/", true);
      web.send(302, "text/plain", "");
    });
  }
  web.begin();
  up = true;
  wifi_config_t cfg;
  esp_wifi_get_config(WIFI_IF_AP, &cfg);   // what the radio really uses, not what we asked for
  Serial.printf("hotspot %s up at %s, %s\n", ssid, WiFi.softAPIP().toString().c_str(),
                cfg.ap.authmode == WIFI_AUTH_OPEN ? "OPEN (no password)" : "SECURED (asks for a password)");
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
  static uint8_t lastStations = 0;
  uint8_t st = up ? WiFi.softAPgetStationNum() : 0;
  if (st == 0 && lastStations > 0 && hooks.undo) hooks.undo();   // unsaved changes don't outlive the visit
  lastStations = st;
  bool want = timer.tick(now, st);
  if (want && !up) start();
  else if (!want && up) stop();
  if (up) {
    dns.processNextRequest();
    web.handleClient();
  }
}

}  // namespace net
