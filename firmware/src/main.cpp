// Tonie rocket firmware v1 (2026-12-19). Behavior and looks live in firmware/lib/rocket (host
// tested); this file is the hardware: pins, LED chains, I2S audio, settings kept in flash.
//
// What it does (decisions: docs/firmware-kickoff.md, spec Behavior section):
//   LAUNCH tap (on release)  27 s launch: launch.wav + the flame look approved 12-16, CRT blinking
//                            to lift-off; ends in the sky-blue breathing. Presses during it ignored.
//   LAUNCH hold 2 s          nightlight, if turned on in the settings (silent; color, level and
//                            15/30/60 min from the settings); a press ends it.
//   Sound switch flick       up = louder, down = quieter (Off / Quiet / Loud), chirp at the new
//                            level, saved in flash. Hold UP 3 s: hotspot back on for 10 min.
//   Hotspot                  "Rocket-XXXX", 10 min after power-up (hotspot.h): the settings page
//                            (settings_page.h) and firmware updates.
//   Idle                     flame breathes sky blue (dithered), CRT breathes green, LAUNCH sign 10.
// Serial (115200): prints what happens. Keys: l = tap LAUNCH, n = hold LAUNCH, u / d = flick the
// switch up / down, U = hold it up (hotspot), ? = status.
#include <Arduino.h>
#include <Adafruit_NeoPixel.h>
#include <Preferences.h>
#include <driver/i2s.h>
#include "rocket_logic.h"
#include "flame.h"
#include "wav.h"
#include "settings.h"
#include "led_map.h"   // tools/led-test/src, generated from cad/flame/led_map.csv (one copy only)
#include "hotspot.h"

using namespace rocket;

// ---- Pins (docs/carrier-board.md, "Mill version laid out") --------------------------------
#if defined(BOARD_V1)
constexpr int PIN_BTN = D0, PIN_BTN_LED = D1, PIN_FLAME = D2;
constexpr int PIN_SW_A = D4 /* LOUD */, PIN_SW_B = D3 /* QUIET */;
constexpr int PIN_I2S_BCLK = D8, PIN_I2S_LRC = D9, PIN_I2S_DIN = D10;
constexpr bool HAS_CONSOLE_CHAIN = false;   // V1: the button LED is a PWM gate on D1
#else   // BOARD_MILL, the one being built
constexpr int PIN_BTN = D0, PIN_CONSOLE = D1, PIN_FLAME = D2;
constexpr int PIN_SW_A = D3 /* LOUD */, PIN_SW_B = D4 /* QUIET */;
constexpr int PIN_I2S_LRC = D8, PIN_I2S_BCLK = D9, PIN_I2S_DIN = D10;
constexpr bool HAS_CONSOLE_CHAIN = true;
#endif
// The switch is momentary: which flick reaches which pin depends on how it is mounted. Flip this
// after the first test if up makes it quieter (docs/firmware-kickoff.md, item 5).
constexpr bool SWITCH_UP_IS_A = true;

// ---- Fixed limits (the page's values live in Settings, settings.h) -------------------------------
constexpr float LED_BUDGET_MA = 1500;      // firmware limit, flame + console (cap NOT decided:
                                           // the peak estimate is printed after every launch)
constexpr uint8_t CRT_PX = 3;              // count on the bench (console-test 'w'); 2 or 3
constexpr uint8_t LAUNCH_PX = 5;
Settings live, saved;                      // live = what the rocket shows now; saved = in flash
Levels levels;                             // from live.quiet / live.loud (read by the audio task)

// ---- Hardware -------------------------------------------------------------------------------
extern const uint8_t launch_wav_start[] asm("_binary_sounds_firmware_launch_wav_start");
extern const uint8_t launch_wav_end[] asm("_binary_sounds_firmware_launch_wav_end");

Adafruit_NeoPixel flameStrip(MAP_LEDS, PIN_FLAME, NEO_GRB + NEO_KHZ800);
#if !defined(BOARD_V1)
Adafruit_NeoPixel consoleStrip(CRT_PX + LAUNCH_PX, PIN_CONSOLE, NEO_GRB + NEO_KHZ800);
#endif
Preferences prefs;
Controller controller;
SoundSwitch soundSwitch;
Flame flame;
Dither dither;
WavInfo wav;
volatile Sound sound = Sound::Quiet;

float frameF[MAP_LEDS * 3];
uint8_t frame8[MAP_LEDS * 3];

// ---- Audio: one task on core 0 plays the clip or a chirp; the gain is read live -------------
enum AudioKind : uint8_t { PLAY_LAUNCH = 1, CHIRP_UP = 2, CHIRP_DOWN = 3, PLAY_SAMPLE = 4 };
struct AudioCmd { uint8_t kind; uint8_t pct; };   // pct 0 = follow the switch, else a fixed level
QueueHandle_t audioQ;
volatile bool audioBusy = false, audioAbort = false;
volatile uint8_t fixedPct = 0;

static void writeMono(int16_t* mono, size_t n) {
  static int16_t frames[256 * 2];
  uint16_t g = fixedPct ? (uint16_t)((uint32_t)fixedPct * 256 / 100) : gainQ8(sound, levels);
  for (size_t j = 0; j < n; j++) frames[2 * j] = frames[2 * j + 1] = applyGain(mono[j], g);
  size_t written;
  i2s_write(I2S_NUM_0, frames, n * 4, &written, portMAX_DELAY);
}

static void audioTask(void*) {
  static int16_t mono[256];
  for (;;) {
    AudioCmd cmd;
    if (xQueueReceive(audioQ, &cmd, portMAX_DELAY) != pdTRUE) continue;
    audioBusy = true;
    audioAbort = false;
    fixedPct = cmd.pct;
    if (cmd.kind == PLAY_SAMPLE) {   // 2.5 s of the roar (from 7 s), so Play sounds like a launch
      const uint32_t from = wav.sampleRate * 7, total = wav.sampleRate * 5 / 2, fadeN = wav.sampleRate / 5;
      for (uint32_t i = 0; i < total && !audioAbort; i += 256) {
        uint32_t k = total - i < 256 ? total - i : 256;
        memcpy(mono, wav.data + 2 * (from + i), k * 2);
        for (uint32_t j = 0; j < k; j++) {
          uint32_t s = i + j;
          float env = s < fadeN / 10 ? s / (fadeN / 10.0f) : s > total - fadeN ? (total - s) / (float)fadeN : 1;
          mono[j] = (int16_t)(mono[j] * env);
        }
        writeMono(mono, k);
      }
    } else if (cmd.kind == PLAY_LAUNCH) {
      uint32_t n = wav.dataLen / 2;
      for (uint32_t i = 0; i < n && !audioAbort; i += 256) {
        uint32_t k = n - i < 256 ? n - i : 256;
        memcpy(mono, wav.data + 2 * i, k * 2);   // embedded data may be unaligned
        writeMono(mono, k);
      }
    } else {   // a 90 ms chirp, higher going up; 8 ms fades so it doesn't click
      const float hz = cmd.kind == CHIRP_UP ? 1760 : 1175;
      const uint32_t total = wav.sampleRate * 90 / 1000, fadeN = wav.sampleRate * 8 / 1000;
      for (uint32_t i = 0; i < total; i += 256) {
        uint32_t k = total - i < 256 ? total - i : 256;
        for (uint32_t j = 0; j < k; j++) {
          uint32_t s = i + j;
          float env = s < fadeN ? s / (float)fadeN : s > total - fadeN ? (total - s) / (float)fadeN : 1;
          mono[j] = (int16_t)(12000 * env * sinf(2 * (float)M_PI * hz * s / wav.sampleRate));
        }
        writeMono(mono, k);
      }
    }
    i2s_zero_dma_buffer(I2S_NUM_0);
    fixedPct = 0;
    audioBusy = false;
  }
}

static void setupI2S() {
  i2s_config_t cfg = {};
  cfg.mode = (i2s_mode_t)(I2S_MODE_MASTER | I2S_MODE_TX);
  cfg.sample_rate = wav.sampleRate;
  cfg.bits_per_sample = I2S_BITS_PER_SAMPLE_16BIT;
  cfg.channel_format = I2S_CHANNEL_FMT_RIGHT_LEFT;
  cfg.communication_format = I2S_COMM_FORMAT_STAND_I2S;
  cfg.dma_buf_count = 8;
  cfg.dma_buf_len = 256;
  cfg.tx_desc_auto_clear = true;   // silence, not a repeated buffer, if the task falls behind
  i2s_driver_install(I2S_NUM_0, &cfg, 0, nullptr);
  i2s_pin_config_t pins = {};
  pins.mck_io_num = I2S_PIN_NO_CHANGE;
  pins.bck_io_num = PIN_I2S_BCLK;
  pins.ws_io_num = PIN_I2S_LRC;
  pins.data_out_num = PIN_I2S_DIN;
  pins.data_in_num = I2S_PIN_NO_CHANGE;
  i2s_set_pin(I2S_NUM_0, &pins);
}

// ---- LEDs -------------------------------------------------------------------------------------
float launchPeakMa = 0;
uint32_t launchStartMs = 0;
// While a slider is dragged the idle flame shows what it sets, for a few seconds.
enum Preview : uint8_t { PREVIEW_NONE, PREVIEW_FLAME, PREVIEW_NIGHT };
Preview preview = PREVIEW_NONE;
uint32_t previewUntil = 0;
constexpr uint32_t PREVIEW_MS = 3000;

static void showFlame(const ButtonOut& o, uint32_t now, float breathT0) {
  float t = now / 1000.0f;
  if (preview != PREVIEW_NONE && (o.mode != Mode::Idle || (int32_t)(previewUntil - now) <= 0)) preview = PREVIEW_NONE;
  uint8_t cap;
  if (o.mode == Mode::Launch || preview == PREVIEW_FLAME) {
    flame.launch(t, o.mode == Mode::Launch ? o.t / 1000.0f : 12.0f, frameF);   // 12 s = mid roar
    cap = capFromPct(live.flame);
  } else if (o.mode == Mode::Nightlight || preview == PREVIEW_NIGHT) {
    flame.nightlight(nightRgb(live.nightColor), frameF);
    cap = capFromPct(live.nightLevel);
  } else {
    flame.breathe(t - breathT0, frameF);
    cap = capFromPct(live.glow);
  }
  const float k = cap / 255.0f;
  float sum = 0;
  for (int i = 0; i < MAP_LEDS * 3; i++) { frameF[i] *= k; sum += frameF[i]; }
  float s = limitScale((uint32_t)sum, MAP_LEDS + CRT_PX + LAUNCH_PX, LED_BUDGET_MA);
  if (s < 1) for (int i = 0; i < MAP_LEDS * 3; i++) frameF[i] *= s;
  if (o.mode == Mode::Launch) {
    float ma = kMaIdlePerLed * MAP_LEDS + kMaPerUnit * sum * s;
    if (ma > launchPeakMa) launchPeakMa = ma;
  }
  dither.apply(frameF, frame8, MAP_LEDS);
  for (int i = 0; i < MAP_LEDS; i++)
    flameStrip.setPixelColor(i, frame8[i * 3], frame8[i * 3 + 1], frame8[i * 3 + 2]);
  flameStrip.show();
}

static void showConsole(const ButtonOut& o, uint32_t now) {
  // The nightlight preview shows the console's nightlight levels too (its own slider, 12-19).
  bool night = o.mode == Mode::Nightlight || (o.mode == Mode::Idle && preview == PREVIEW_NIGHT);
  ConsoleLevels c = consoleLevels(night ? Mode::Nightlight : o.mode, o.t, now);
  uint8_t pct = night ? live.nightConsole : live.sign;
  c.crt = scaleSign(c.crt, pct);
  c.backlight = scaleSign(c.backlight, pct);
#if defined(BOARD_V1)
  ledcWrite(0, c.crt);
#else
  for (int i = 0; i < CRT_PX; i++) consoleStrip.setPixelColor(i, 0, c.crt, 0);          // pure green
  for (int i = 0; i < LAUNCH_PX; i++) consoleStrip.setPixelColor(CRT_PX + i, c.backlight, c.backlight, c.backlight);
  consoleStrip.show();
#endif
}

// ---- Setup / loop ---------------------------------------------------------------------------------
static const char* soundName(Sound s) { return s == Sound::Loud ? "Loud" : s == Sound::Quiet ? "Quiet" : "Off"; }

static void apply() {
  levels.quietPct = live.quiet;
  levels.loudPct = live.loud;
  controller.nightlightEnabled = live.nightOn;
  controller.nightlightMs = live.nightMin * 60UL * 1000UL;
}

static void loadSettings() {
  uint8_t blob[sizeof(Settings)];
  size_t len = prefs.getBytesLength("cfg");
  if (len > sizeof blob) len = 0;
  if (len) prefs.getBytes("cfg", blob, len);
  saved = live = loadBlob(len ? blob : nullptr, len);
  apply();
}

static void startLaunch(uint32_t now);

static String stateJson() {
  const char* m = controller.mode() == Mode::Launch ? "launch" : controller.mode() == Mode::Nightlight ? "night" : "idle";
  char b[400];
  snprintf(b, sizeof b,
           "{\"v\":\"%s\",\"sound\":\"%s\",\"mode\":\"%s\",\"t\":%lu,\"dirty\":%s,\"s\":{\"flame\":%u,\"glow\":%u,"
           "\"sign\":%u,\"quiet\":%u,\"loud\":%u,\"nightOn\":%u,\"nightColor\":%u,\"nightLevel\":%u,\"nightMin\":%u,\"nightConsole\":%u}}",
           FW_VERSION, soundName(sound), m, (unsigned long)(controller.mode() == Mode::Launch ? millis() - launchStartMs : 0),
           sameSettings(live, saved) ? "false" : "true", live.flame, live.glow, live.sign, live.quiet, live.loud, live.nightOn,
           live.nightColor, live.nightLevel, live.nightMin, live.nightConsole);
  return String(b);
}

static void hookPage() {
  net::hooks.isBusy = [] { return controller.mode() == Mode::Launch; };
  net::hooks.stateJson = stateJson;
  net::hooks.set = [](const char* k, int v) {
    if (!setSetting(live, k, v)) return false;
    apply();
    if (!strcmp(k, "flame")) { preview = PREVIEW_FLAME; previewUntil = millis() + PREVIEW_MS; }
    else if (!strncmp(k, "night", 5) && live.nightOn) { preview = PREVIEW_NIGHT; previewUntil = millis() + PREVIEW_MS; }
    return true;
  };
  net::hooks.save = [] {
    saved = live;
    prefs.putBytes("cfg", &saved, sizeof saved);
    Serial.println("settings saved");
  };
  net::hooks.undo = [] {
    if (sameSettings(live, saved)) return;
    live = saved;
    apply();
    Serial.println("settings: unsaved changes dropped");
  };
  net::hooks.defaults = [] { live = Settings(); apply(); };
  net::hooks.launch = [] { controller.startLaunch(millis()); };
  net::hooks.stopLaunch = [] {
    controller.stop(millis());
    audioAbort = true;
  };
  net::hooks.play = [](bool loud) {
    if (audioBusy || controller.mode() == Mode::Launch) return;
    AudioCmd c{PLAY_SAMPLE, loud ? live.loud : live.quiet};
    xQueueSend(audioQ, &c, 0);
  };
}

void setup() {
  Serial.begin(115200);
  pinMode(PIN_BTN, INPUT_PULLUP);   // CRT microswitch wired NO to GND: pressed = LOW
  pinMode(PIN_SW_A, INPUT_PULLUP);  // switch common to GND
  pinMode(PIN_SW_B, INPUT_PULLUP);

  prefs.begin("rocket", false);
  uint8_t snd = prefs.getUChar("snd", (uint8_t)Sound::Quiet);
  sound = snd <= 2 ? (Sound)snd : Sound::Quiet;
  loadSettings();

  flameStrip.begin();
  flameStrip.setBrightness(255);    // scaling is done in showFlame, by the settings and the limit
  flameStrip.show();
#if defined(BOARD_V1)
  ledcSetup(0, 5000, 8);
  ledcAttachPin(PIN_BTN_LED, 0);
#else
  consoleStrip.begin();
  consoleStrip.setBrightness(255);
  consoleStrip.show();
#endif
  // Warm-spread runs: bottom LED of L1 and of R1 (led_map.h RUNS[0], RUNS[3]).
  const uint16_t bottoms[2] = {(uint16_t)(RUNS[0].start + RUNS[0].n - 1), (uint16_t)(RUNS[3].start + RUNS[3].n - 1)};
  flame.begin(LED_X, LED_Y, MAP_LEDS, bottoms, 2, esp_random());
  dither.begin(MAP_LEDS, esp_random());

  if (!parseWav(launch_wav_start, launch_wav_end - launch_wav_start, wav)) {
    Serial.println("FAULT: launch.wav did not parse");
    for (;;) {   // fault: the flame blinks red, nothing else runs
      flameStrip.fill((millis() / 250) % 2 ? flameStrip.Color(40, 0, 0) : 0);
      flameStrip.show();
      delay(20);
    }
  }
  Serial.printf("rocket v1: launch.wav %u Hz %u ch %u bit %.1f s; sound %s\n", wav.sampleRate, wav.channels,
                wav.bits, wav.dataLen / 2.0f / wav.sampleRate, soundName(sound));
  setupI2S();
  audioQ = xQueueCreate(4, sizeof(AudioCmd));
  xTaskCreatePinnedToCore(audioTask, "audio", 4096, nullptr, 5, nullptr, 0);

  hookPage();
  net::begin(millis());
}

void loop() {
  static Mode lastMode = Mode::Idle;
  static float breathT0 = 0;
  static uint32_t fakeBtnUntil = 0, fakeSwUntil = 0;
  static bool fakeSwUp = false;
  uint32_t now = millis();

  while (Serial.available()) {
    char c = Serial.read();
    if (c == 'l') fakeBtnUntil = now + 150;
    else if (c == 'n') fakeBtnUntil = now + 2300;
    else if (c == 'u' || c == 'd') { fakeSwUp = c == 'u'; fakeSwUntil = now + 150; }
    else if (c == 'U') { fakeSwUp = true; fakeSwUntil = now + 3200; }   // hold up: hotspot
    else if (c == '?') Serial.printf("%s; mode %d, sound %s, cap %u, budget %.0f mA\n", net::stations().c_str(), (int)controller.mode(),
                                     soundName(sound), capFromPct(live.flame), LED_BUDGET_MA);
  }

  bool fakeSw = (int32_t)(fakeSwUntil - now) > 0;
  bool a = !digitalRead(PIN_SW_A), b = !digitalRead(PIN_SW_B);
  bool up = (SWITCH_UP_IS_A ? a : b) || (fakeSw && fakeSwUp);
  bool down = (SWITCH_UP_IS_A ? b : a) || (fakeSw && !fakeSwUp);
  SwitchEvent ev = soundSwitch.tick(up, down, now);
  if (ev == SwitchEvent::StepUp || ev == SwitchEvent::StepDown) {
    Sound next = stepSound(sound, ev == SwitchEvent::StepUp ? +1 : -1);
    if (next != sound) {
      sound = next;
      prefs.putUChar("snd", (uint8_t)sound);
      Serial.printf("sound %s (saved)\n", soundName(sound));
      if (sound != Sound::Off && !audioBusy) {   // no chirp at Off, none over a launch
        AudioCmd cmd{(uint8_t)(ev == SwitchEvent::StepUp ? CHIRP_UP : CHIRP_DOWN), 0};
        xQueueSend(audioQ, &cmd, 0);
      }
    }
  } else if (ev == SwitchEvent::HoldUp) {
    net::request(now);
    Serial.println("switch held up: hotspot on for 10 min");
  } else if (ev == SwitchEvent::HoldDown) {
    Serial.println("switch held down: nothing in v1 (all-off later)");
  }

  bool pressed = !digitalRead(PIN_BTN) || (int32_t)(fakeBtnUntil - now) > 0;
  ButtonOut o = controller.tick(pressed, now);
  if (o.startLaunch) {
    AudioCmd cmd{PLAY_LAUNCH, 0};
    xQueueReset(audioQ);   // a pending chirp must not delay the countdown
    audioAbort = true;     // nor a Play sample still running
    xQueueSend(audioQ, &cmd, 0);
    launchPeakMa = 0;
    launchStartMs = now;
  }
  if (o.mode != lastMode) {
    if (lastMode == Mode::Launch) Serial.printf("launch done: LED peak ~%.0f mA (estimate)\n", launchPeakMa);
    Serial.printf("mode %s at %lu ms\n", o.mode == Mode::Launch ? "LAUNCH" : o.mode == Mode::Nightlight ? "NIGHTLIGHT" : "idle", now);
    if (o.mode == Mode::Idle) breathT0 = now / 1000.0f;   // the breath starts at its floor
    if (lastMode == Mode::Launch && o.mode != Mode::Launch) audioAbort = true;   // Stop from the page
    lastMode = o.mode;
  }

  net::loop(now);
  showFlame(o, now, breathT0);
  showConsole(o, now);
  delay(1);   // fast frames: the dim breathing's dither needs them (tools/led-test BREATHE)
}
