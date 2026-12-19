#include "settings.h"
#include <string.h>

namespace rocket {

static int clampi(int v, int lo, int hi) { return v < lo ? lo : v > hi ? hi : v; }

uint8_t capFromPct(uint8_t pct) {
  if (pct > 100) pct = 100;
  return (uint8_t)(((uint32_t)pct * kCapAt100 + 50) / 100);
}

uint8_t scaleSign(uint8_t level, uint8_t pct) {
  uint32_t v = ((uint32_t)level * pct + 25) / 50;
  return v > 255 ? 255 : (uint8_t)v;
}

uint32_t nightRgb(uint8_t color) {
  switch ((NightColor)color) {
    case NightColor::Sky:  return 0x87CEEB;
    case NightColor::Warm: return 0xFFE4C4;
    default:               return 0xFFA030;   // amber, the v1 nightlight
  }
}

void sanitize(Settings& s) {
  s.version = kSettingsVersion;
  s.flame = clampi(s.flame, 10, 100);
  s.glow = clampi(s.glow, 0, 100);
  s.sign = clampi(s.sign, 0, 100);
  s.loud = clampi(s.loud, 10, 100);
  s.quiet = clampi(s.quiet, 5, s.loud - 5);
  s.nightOn = s.nightOn ? 1 : 0;
  s.nightColor = clampi(s.nightColor, 0, 2);
  s.nightLevel = clampi(s.nightLevel, 5, 100);
  if (s.nightMin != 15 && s.nightMin != 30 && s.nightMin != 60) s.nightMin = 30;
  s.nightConsole = clampi(s.nightConsole, 0, 100);
}

bool setSetting(Settings& s, const char* k, int v) {
  if (!strcmp(k, "flame")) s.flame = clampi(v, 0, 100);
  else if (!strcmp(k, "glow")) s.glow = clampi(v, 0, 100);
  else if (!strcmp(k, "sign")) s.sign = clampi(v, 0, 100);
  else if (!strcmp(k, "loud")) s.loud = clampi(v < s.quiet + 5 ? s.quiet + 5 : v, 0, 100);
  else if (!strcmp(k, "quiet")) s.quiet = clampi(v > s.loud - 5 ? s.loud - 5 : v, 0, 100);
  else if (!strcmp(k, "nightOn")) s.nightOn = v ? 1 : 0;
  else if (!strcmp(k, "nightColor")) s.nightColor = clampi(v, 0, 2);
  else if (!strcmp(k, "nightLevel")) s.nightLevel = clampi(v, 0, 100);
  else if (!strcmp(k, "nightConsole")) s.nightConsole = clampi(v, 0, 100);
  else if (!strcmp(k, "nightMin")) s.nightMin = v <= 20 ? 15 : v <= 45 ? 30 : 60;
  else return false;
  sanitize(s);
  return true;
}

bool sameSettings(const Settings& a, const Settings& b) { return memcmp(&a, &b, sizeof a) == 0; }

// Size of each version's struct, all uint8_t fields: v1 had 10, v2 added nightConsole.
static size_t sizeOfVersion(uint8_t v) { return v == 1 ? 10 : v == kSettingsVersion ? sizeof(Settings) : 0; }

Settings loadBlob(const uint8_t* blob, size_t len) {
  Settings s;
  if (blob && len >= 1 && len <= sizeof s && sizeOfVersion(blob[0]) == len) memcpy(&s, blob, len);
  sanitize(s);
  return s;
}

}  // namespace rocket
