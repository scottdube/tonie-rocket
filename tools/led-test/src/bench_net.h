// Bench only (2026-12-16): Wi-Fi, firmware upload over HTTP and keys over HTTP, so the flame test
// runs without the USB cable. The rocket itself has no Wi-Fi at its home; its firmware updates
// through its own on-demand hotspot (docs/firmware-kickoff.md). This file is not that.
//
// Needs src/wifi_secrets.h (gitignored, never in the public repo):
//   #define WIFI_SSID "..."      #define WIFI_PASS "..."      #define OTA_TOKEN "..."
// Without it the sketch builds and runs as before, USB only.
//
//   GET  /             status (IP, mode, cap)
//   GET  /k?c=<keys>   the same keys as USB serial (e.g. c=l launch, c=%23FFA030 for '#FFA030');
//                      answers with what the sketch printed
//   POST /update?t=<OTA_TOKEN>   multipart "firmware" = .pio/build/<env>/firmware.bin, then reboot
// Uploads are host -> board only (plain HTTP), so they work from the laptop's VLAN into the IoT
// one; ArduinoOTA was rejected because its board connects back to the host, which that can block.
#pragma once
#if __has_include("wifi_secrets.h")
#include "wifi_secrets.h"
#include <WiFi.h>
#include <WebServer.h>
#include <ESPmDNS.h>
#include <Update.h>
#define BENCH_NET 1

WebServer web(80);
bool netUp = false;
int lastDiscReason = 0, discCount = 0;   // why the last connect attempt dropped (esp_wifi reason code)
String wifiEvents;                       // event ids in order, for 'i' (debugging the first connect)

void netBegin() {
  WiFi.onEvent([](WiFiEvent_t, WiFiEventInfo_t info) {
    lastDiscReason = info.wifi_sta_disconnected.reason; discCount++;
  }, ARDUINO_EVENT_WIFI_STA_DISCONNECTED);
  WiFi.onEvent([](WiFiEvent_t e, WiFiEventInfo_t) {
    if (wifiEvents.length() < 200) wifiEvents += String((int)e) + " ";
  });
  WiFi.mode(WIFI_STA);
  WiFi.setHostname("tonie-flame");
  WiFi.setSleep(false);              // answers keys at once instead of on the next beacon
  WiFi.begin(WIFI_SSID, WIFI_PASS);  // not waited for: the flame runs while it connects

  web.on("/", HTTP_GET, [] {
    String s = "tonie-flame " + WiFi.localIP().toString() + " rssi " + String(WiFi.RSSI()) +
               " cap " + String(cap) + "\n";
    web.send(200, "text/plain", s);
  });
  web.on("/k", HTTP_GET, [] {
    String keys = web.arg("c");
    con.cap_ = ""; con.capturing = true;
    inq += keys;
    for (int c; (c = nextKey()) >= 0; ) handleKey(c);
    con.capturing = false;
    web.send(200, "text/plain", con.cap_);
  });
  web.on("/update", HTTP_POST,
    [] {                              // after the upload
      bool ok = !Update.hasError() && web.arg("t") == OTA_TOKEN;
      web.send(ok ? 200 : 500, "text/plain", ok ? "OK, rebooting\n" : "FAILED\n");
      delay(300);
      if (ok) ESP.restart();
    },
    [] {                              // the upload, chunk by chunk
      HTTPUpload &u = web.upload();
      if (web.arg("t") != OTA_TOKEN) return;
      if (u.status == UPLOAD_FILE_START) {
        strip.clear(); strip.show();  // dark while flashing
        Serial.printf("OTA %s\n", u.filename.c_str());
        Update.begin(UPDATE_SIZE_UNKNOWN);
      } else if (u.status == UPLOAD_FILE_WRITE) {
        Update.write(u.buf, u.currentSize);
      } else if (u.status == UPLOAD_FILE_END) {
        Update.end(true);
        Serial.printf("OTA %u bytes, %s\n", u.totalSize, Update.hasError() ? "error" : "ok");
      }
    });
}

void netLoop() {
  if (!netUp && WiFi.status() == WL_CONNECTED) {
    netUp = true;
    MDNS.begin("tonie-flame");
    web.begin();
    con.printf("wifi up: http://%s/  (tonie-flame.local)\n", WiFi.localIP().toString().c_str());
  }
  if (netUp && WiFi.status() != WL_CONNECTED) netUp = false;
  // The core gives up after a few refusals (reason 39 seen 12-16): try again every 20 s.
  static uint32_t lastTry = 0;
  // Only when it has really dropped: status 0 (IDLE) is normal while IoT's DHCP takes 30-40 s.
  wl_status_t st = WiFi.status();
  if (!netUp && (st == WL_DISCONNECTED || st == WL_CONNECT_FAILED || st == WL_NO_SSID_AVAIL)
      && millis() - lastTry > 45000) {
    lastTry = millis();
    WiFi.disconnect(); WiFi.begin(WIFI_SSID, WIFI_PASS);
  }
  if (netUp) web.handleClient();
}
#else
void netBegin() {}
void netLoop() {}
#endif
