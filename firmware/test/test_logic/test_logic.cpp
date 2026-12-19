#include <unity.h>
#include <string.h>
#include "rocket_logic.h"
#include "flame.h"
#include "settings.h"

using namespace rocket;

// Drives the controller in 5 ms ticks, like loop() does.
struct Sim {
  Controller c;
  uint32_t now;
  int starts = 0;
  ButtonOut last;
  explicit Sim(uint32_t start = 1000) : now(start) {}
  void run(bool raw, uint32_t ms) {
    for (uint32_t i = 0; i < ms; i += 5) {
      last = c.tick(raw, now);
      if (last.startLaunch) starts++;
      now += 5;
    }
  }
  void tap() { run(false, 100); run(true, 200); run(false, 100); }
  void hold() { run(false, 100); run(true, 2100); run(false, 100); }
};

void setUp() {}
void tearDown() {}

// ---- LAUNCH button ----
void test_tap_launches_on_release_not_press() {
  Sim s; s.run(false, 100); s.run(true, 200);
  TEST_ASSERT_EQUAL(Mode::Idle, s.last.mode);   // still held: nothing yet
  TEST_ASSERT_EQUAL(0, s.starts);
  s.run(false, 100);
  TEST_ASSERT_EQUAL(Mode::Launch, s.last.mode);
  TEST_ASSERT_EQUAL(1, s.starts);
}

void test_hold_2s_is_nightlight_without_launch() {
  Sim s; s.run(false, 100); s.run(true, 2100);
  TEST_ASSERT_EQUAL(Mode::Nightlight, s.last.mode);   // fires while still held
  s.run(false, 100);
  TEST_ASSERT_EQUAL(Mode::Nightlight, s.last.mode);
  TEST_ASSERT_EQUAL(0, s.starts);
}

void test_hold_does_nothing_when_nightlight_disabled() {
  Sim s; s.c.nightlightEnabled = false; s.hold();
  TEST_ASSERT_EQUAL(Mode::Idle, s.last.mode);
  TEST_ASSERT_EQUAL(0, s.starts);
}

void test_press_during_launch_ignored() {
  Sim s; s.tap(); s.run(true, 200); s.run(false, 100);
  TEST_ASSERT_EQUAL(1, s.starts);
}

void test_press_held_across_launch_end_does_nothing() {
  Sim s; s.tap(); s.run(true, 28000); s.run(false, 100);
  TEST_ASSERT_EQUAL(Mode::Idle, s.last.mode);
  TEST_ASSERT_EQUAL(1, s.starts);
}

void test_launch_ends_after_clip() {
  Sim s; s.tap(); s.run(false, 26500);
  TEST_ASSERT_EQUAL(Mode::Launch, s.last.mode);
  s.run(false, 1000);
  TEST_ASSERT_EQUAL(Mode::Idle, s.last.mode);
}

void test_nightlight_times_out_at_30_min() {
  Sim s; s.hold(); s.run(false, 29UL * 60UL * 1000UL);
  TEST_ASSERT_EQUAL(Mode::Nightlight, s.last.mode);
  s.run(false, 61UL * 1000UL);
  TEST_ASSERT_EQUAL(Mode::Idle, s.last.mode);
}

void test_press_ends_nightlight_without_launch() {
  Sim s; s.hold(); s.tap();
  TEST_ASSERT_EQUAL(Mode::Idle, s.last.mode);
  TEST_ASSERT_EQUAL(0, s.starts);
}

void test_bounce_shorter_than_debounce_ignored() {
  Sim s; s.run(false, 100); s.run(true, 10); s.run(false, 100);
  TEST_ASSERT_EQUAL(Mode::Idle, s.last.mode);
  TEST_ASSERT_EQUAL(0, s.starts);
}

void test_launch_survives_millis_wrap() {
  Sim s(0xFFFFFFFFu - 1000u); s.tap(); s.run(false, 5000);
  TEST_ASSERT_EQUAL(Mode::Launch, s.last.mode);
  s.run(false, 23000);
  TEST_ASSERT_EQUAL(Mode::Idle, s.last.mode);
}

// ---- Sound switch ----
struct SwSim {
  SoundSwitch sw; uint32_t now = 1000; int up = 0, down = 0, holdUp = 0, holdDown = 0;
  void run(bool u, bool d, uint32_t ms) {
    for (uint32_t i = 0; i < ms; i += 5) {
      SwitchEvent e = sw.tick(u, d, now);
      up += e == SwitchEvent::StepUp; down += e == SwitchEvent::StepDown;
      holdUp += e == SwitchEvent::HoldUp; holdDown += e == SwitchEvent::HoldDown;
      now += 5;
    }
  }
};

void test_flick_steps_on_release_only() {
  SwSim s; s.run(false, false, 100); s.run(true, false, 200);
  TEST_ASSERT_EQUAL(0, s.up);
  s.run(false, false, 100);
  TEST_ASSERT_EQUAL(1, s.up);
  s.run(false, true, 200); s.run(false, false, 100);
  TEST_ASSERT_EQUAL(1, s.down);
}

void test_switch_hold_fires_once_and_does_not_step() {
  SwSim s; s.run(false, false, 100); s.run(true, false, 5000); s.run(false, false, 100);
  TEST_ASSERT_EQUAL(1, s.holdUp);
  TEST_ASSERT_EQUAL(0, s.up);
  s.run(false, true, 3100); s.run(false, false, 100);
  TEST_ASSERT_EQUAL(1, s.holdDown);
  TEST_ASSERT_EQUAL(0, s.down);
}

void test_switch_in_between_hold_does_nothing() {
  SwSim s; s.run(false, false, 100); s.run(true, false, 2000); s.run(false, false, 100);
  TEST_ASSERT_EQUAL(0, s.up);
  TEST_ASSERT_EQUAL(0, s.holdUp);
}

void test_step_sound_clamps() {
  TEST_ASSERT_EQUAL(Sound::Quiet, stepSound(Sound::Off, +1));
  TEST_ASSERT_EQUAL(Sound::Loud, stepSound(Sound::Quiet, +1));
  TEST_ASSERT_EQUAL(Sound::Loud, stepSound(Sound::Loud, +1));
  TEST_ASSERT_EQUAL(Sound::Off, stepSound(Sound::Off, -1));
  TEST_ASSERT_EQUAL(Sound::Quiet, stepSound(Sound::Loud, -1));
}

// ---- Settings page hooks ----
void test_page_launch_fires_once_and_runs_the_clip() {
  Sim s; s.run(false, 100);
  s.c.startLaunch(s.now);
  s.run(false, 100);
  TEST_ASSERT_EQUAL(1, s.starts);
  TEST_ASSERT_EQUAL(Mode::Launch, s.last.mode);
  s.c.startLaunch(s.now);                 // a second Test launch during one does nothing
  s.run(false, 100);
  TEST_ASSERT_EQUAL(1, s.starts);
}

void test_page_stop_ends_launch() {
  Sim s; s.tap(); s.run(false, 3000);
  s.c.stop(s.now); s.run(false, 100);
  TEST_ASSERT_EQUAL(Mode::Idle, s.last.mode);
}

void test_nightlight_length_follows_setting() {
  Sim s; s.c.nightlightMs = 15UL * 60UL * 1000UL; s.hold();
  s.run(false, 14UL * 60UL * 1000UL);
  TEST_ASSERT_EQUAL(Mode::Nightlight, s.last.mode);
  s.run(false, 61UL * 1000UL);
  TEST_ASSERT_EQUAL(Mode::Idle, s.last.mode);
}

void test_settings_defaults_keep_the_bench_look() {
  Settings d;
  TEST_ASSERT_EQUAL(90, capFromPct(d.flame));   // the cap the look was approved at
  TEST_ASSERT_EQUAL(90, capFromPct(d.glow));
  TEST_ASSERT_EQUAL(10, scaleSign(10, d.sign));  // LAUNCH sign 10/255 (12-17)
  TEST_ASSERT_EQUAL(0, d.nightOn);               // spec: off unless turned on
  TEST_ASSERT_EQUAL(8, scaleSign(kCrtNight, d.nightConsole));   // nightlight console as before
  TEST_ASSERT_EQUAL(10, scaleSign(kBacklight, d.nightConsole));
  TEST_ASSERT_EQUAL(255, scaleSign(200, 100));   // clamped
}

void test_settings_clamp_and_couple() {
  Settings s;
  TEST_ASSERT_FALSE(setSetting(s, "bogus", 5));
  TEST_ASSERT_TRUE(setSetting(s, "flame", 250)); TEST_ASSERT_EQUAL(100, s.flame);
  TEST_ASSERT_TRUE(setSetting(s, "flame", 0));   TEST_ASSERT_EQUAL(10, s.flame);   // never dark
  setSetting(s, "loud", 40); setSetting(s, "quiet", 60);
  TEST_ASSERT_EQUAL(35, s.quiet);                // pushed below Loud
  setSetting(s, "loud", 20);
  TEST_ASSERT_EQUAL(40, s.loud);                 // can't go under Quiet + 5
  setSetting(s, "nightMin", 50); TEST_ASSERT_EQUAL(60, s.nightMin);
  setSetting(s, "nightColor", 9); TEST_ASSERT_EQUAL(2, s.nightColor);
}

void test_settings_sanitize_garbage() {
  Settings s; memset(&s, 0xFF, sizeof s);
  sanitize(s);
  TEST_ASSERT_EQUAL(kSettingsVersion, s.version);
  TEST_ASSERT_EQUAL(100, s.loud); TEST_ASSERT_EQUAL(95, s.quiet);
  TEST_ASSERT_EQUAL(30, s.nightMin); TEST_ASSERT_EQUAL(1, s.nightOn);
}

void test_settings_blob_migrates_v1() {
  Settings mine; setSetting(mine, "flame", 33); setSetting(mine, "nightOn", 1);
  uint8_t v1[10]; memcpy(v1, &mine, 10); v1[0] = 1;          // what a v1 rocket saved
  Settings s = loadBlob(v1, sizeof v1);
  TEST_ASSERT_EQUAL(33, s.flame); TEST_ASSERT_EQUAL(1, s.nightOn);
  TEST_ASSERT_EQUAL(50, s.nightConsole);                     // new field: default
  TEST_ASSERT_EQUAL(kSettingsVersion, s.version);
  Settings same = loadBlob((const uint8_t*)&mine, sizeof mine);
  TEST_ASSERT_TRUE(sameSettings(same, mine));
  uint8_t junk[10] = {7};                                      // unknown version: defaults
  TEST_ASSERT_TRUE(sameSettings(loadBlob(junk, sizeof junk), Settings()));
  setSetting(mine, "nightConsole", 0); TEST_ASSERT_EQUAL(0, mine.nightConsole);   // 0 = dark allowed
}

// ---- Hotspot ----
void test_hotspot_on_10_min_after_power_up() {
  HotspotTimer h; h.begin(0);
  TEST_ASSERT_TRUE(h.tick(kHotspotMs - 1, 0));
  TEST_ASSERT_FALSE(h.tick(kHotspotMs, 0));
  TEST_ASSERT_FALSE(h.tick(kHotspotMs + 60000, 0));   // stays off
}

void test_hotspot_stays_while_connected_then_counts_from_leaving() {
  HotspotTimer h; h.begin(0);
  TEST_ASSERT_TRUE(h.tick(9 * 60000, 1));
  TEST_ASSERT_TRUE(h.tick(25 * 60000, 1));             // way past 10 min, phone still on
  TEST_ASSERT_TRUE(h.tick(25 * 60000 + kHotspotMs - 1, 0));
  TEST_ASSERT_FALSE(h.tick(25 * 60000 + kHotspotMs, 0));
}

void test_hotspot_request_brings_it_back() {
  HotspotTimer h; h.begin(0);
  TEST_ASSERT_FALSE(h.tick(kHotspotMs, 0));
  h.request(3600000);
  TEST_ASSERT_TRUE(h.tick(3600000 + kHotspotMs - 1, 0));
  TEST_ASSERT_FALSE(h.tick(3600000 + kHotspotMs, 0));
}

// ---- Volume ----
void test_gain() {
  Levels lv; lv.quietPct = 25; lv.loudPct = 100;
  TEST_ASSERT_EQUAL_UINT16(0, gainQ8(Sound::Off, lv));
  TEST_ASSERT_EQUAL_UINT16(64, gainQ8(Sound::Quiet, lv));
  TEST_ASSERT_EQUAL_UINT16(256, gainQ8(Sound::Loud, lv));
  lv.loudPct = 200;   // never past the hard ceiling
  TEST_ASSERT_EQUAL_UINT16(256, gainQ8(Sound::Loud, lv));
  TEST_ASSERT_EQUAL_INT16(250, applyGain(1000, 64));
  TEST_ASSERT_EQUAL_INT16(-32768, applyGain(-32768, 256));
  TEST_ASSERT_EQUAL_INT16(0, applyGain(12345, 0));
}

// ---- Current limit ----
void test_limit_scale() {
  TEST_ASSERT_EQUAL_FLOAT(1.0f, limitScale(0, 107, 1000));
  // 107 LEDs full white = 107*765 units * 0.054 = ~4420 mA + 107 idle: must be cut hard.
  float s = limitScale(107u * 765u, 107, 1200);
  TEST_ASSERT_FLOAT_WITHIN(0.01f, (1200.0f - 107) / (107 * 765 * kMaPerUnit), s);
  TEST_ASSERT_EQUAL_FLOAT(0.0f, limitScale(1000, 107, 50));
}

// ---- Flame looks ----
static Flame flame;
static float buf[kMaxLeds * 3];
static void setupFlame() {
  static const float X[6] = {19, 19, 0, 0, -19, -19};
  static const float Y[6] = {-22, -133, -32, -211, -22, -133};
  static const uint16_t bottoms[2] = {1, 5};
  flame.begin(X, Y, 6, bottoms, 2, 42);
}

void test_launch_ends_in_sky_breath_floor() {
  setupFlame();
  flame.launch(30.0f, 27.0f, buf);
  static float sky[kMaxLeds * 3];
  flame.breathe(0, sky);   // the breath starts at its floor
  for (int c = 0; c < 3; c++) TEST_ASSERT_FLOAT_WITHIN(0.01f, sky[c], buf[c]);
}

void test_launch_values_in_range_and_roar_is_bright() {
  setupFlame();
  float peak = 0;
  for (float lt = 0; lt < 27.0f; lt += 0.1f) {
    flame.launch(100 + lt, lt, buf);
    for (int i = 0; i < 18; i++) {
      TEST_ASSERT_TRUE(buf[i] >= 0 && buf[i] <= 255);
      if (lt > 12 && lt < 22 && buf[i] > peak) peak = buf[i];
    }
  }
  TEST_ASSERT_TRUE(peak > 200);
}

void test_breathe_range() {
  TEST_ASSERT_FLOAT_WITHIN(0.001f, kBreathFloor, breatheLevel(0));
  TEST_ASSERT_FLOAT_WITHIN(0.001f, 1.0f, breatheLevel(kBreathS / 2));
}

void test_dither_averages_to_target() {
  Dither d; d.begin(1, 7);
  float in[3] = {2.3f, 0.5f, 7.75f};
  uint8_t out[3]; float sum[3] = {0, 0, 0};
  for (int k = 0; k < 400; k++) { d.apply(in, out, 1); for (int c = 0; c < 3; c++) sum[c] += out[c]; }
  for (int c = 0; c < 3; c++) TEST_ASSERT_FLOAT_WITHIN(0.02f, in[c], sum[c] / 400);
}

void test_console_not_in_unison() {
  ConsoleLevels a = consoleLevels(Mode::Idle, 0, 0), b = consoleLevels(Mode::Idle, 0, 3000);
  TEST_ASSERT_EQUAL_UINT8(kBacklight, a.backlight);
  TEST_ASSERT_EQUAL_UINT8(kBacklight, b.backlight);   // backlight steady
  TEST_ASSERT_NOT_EQUAL(a.crt, b.crt);                // CRT breathes
  bool lo = false, hi = false;                        // CRT blinks in the countdown
  for (uint32_t t = 0; t < kLiftoffMs; t += 50) {
    uint8_t c = consoleLevels(Mode::Launch, t, 0).crt;
    lo |= c < kCrtLo; hi |= c == kCrtLaunch;
  }
  TEST_ASSERT_TRUE(lo && hi);
  TEST_ASSERT_EQUAL_UINT8(kCrtLaunch, consoleLevels(Mode::Launch, 15000, 0).crt);
}

int main() {
  UNITY_BEGIN();
  RUN_TEST(test_tap_launches_on_release_not_press);
  RUN_TEST(test_hold_2s_is_nightlight_without_launch);
  RUN_TEST(test_hold_does_nothing_when_nightlight_disabled);
  RUN_TEST(test_press_during_launch_ignored);
  RUN_TEST(test_press_held_across_launch_end_does_nothing);
  RUN_TEST(test_launch_ends_after_clip);
  RUN_TEST(test_nightlight_times_out_at_30_min);
  RUN_TEST(test_press_ends_nightlight_without_launch);
  RUN_TEST(test_bounce_shorter_than_debounce_ignored);
  RUN_TEST(test_launch_survives_millis_wrap);
  RUN_TEST(test_flick_steps_on_release_only);
  RUN_TEST(test_switch_hold_fires_once_and_does_not_step);
  RUN_TEST(test_switch_in_between_hold_does_nothing);
  RUN_TEST(test_step_sound_clamps);
  RUN_TEST(test_page_launch_fires_once_and_runs_the_clip);
  RUN_TEST(test_page_stop_ends_launch);
  RUN_TEST(test_nightlight_length_follows_setting);
  RUN_TEST(test_settings_defaults_keep_the_bench_look);
  RUN_TEST(test_settings_clamp_and_couple);
  RUN_TEST(test_settings_sanitize_garbage);
  RUN_TEST(test_settings_blob_migrates_v1);
  RUN_TEST(test_hotspot_on_10_min_after_power_up);
  RUN_TEST(test_hotspot_stays_while_connected_then_counts_from_leaving);
  RUN_TEST(test_hotspot_request_brings_it_back);
  RUN_TEST(test_gain);
  RUN_TEST(test_limit_scale);
  RUN_TEST(test_launch_ends_in_sky_breath_floor);
  RUN_TEST(test_launch_values_in_range_and_roar_is_bright);
  RUN_TEST(test_breathe_range);
  RUN_TEST(test_dither_averages_to_target);
  RUN_TEST(test_console_not_in_unison);
  return UNITY_END();
}
