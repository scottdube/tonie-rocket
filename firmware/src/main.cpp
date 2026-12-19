// Tonie rocket firmware v1 (2026-12-19). Behavior and looks live in firmware/lib/rocket (host
// tested); this file is the hardware: pins, LED chains, I2S audio, the saved sound level.
//
// What it does (decisions: docs/firmware-kickoff.md, spec Behavior section):
//   LAUNCH tap (on release)  27 s launch: launch.wav + the flame look approved 12-16, CRT blinking
//                            to lift-off; ends in the sky-blue breathing. Presses during it ignored.
//   LAUNCH hold 2 s          nightlight (dim amber, silent, 30 min); a press ends it.
//   Sound switch flick       up = louder, down = quieter (Off / Quiet / Loud), chirp at the new
//                            level, saved in flash. Hold UP 3 s: hotspot back on for 10 min.
//   Hotspot                  "Rocket-XXXX", 10 min after power-up (hotspot.h): firmware updates.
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

// ---- Settings that become settings-page values later ----------------------------------------
constexpr uint8_t FLAME_CAP = 90;          // of 255: the cap the look was tuned at on the bench
constexpr float LED_BUDGET_MA = 1500;      // firmware limit, flame + console (cap NOT decided:
                                           // the peak estimate is printed after every launch)
constexpr uint8_t CRT_PX = 3;              // count on the bench (console-test 'w'); 2 or 3
constexpr uint8_t LAUNCH_PX = 5;
Levels levels;                             // Quiet 15 %, Loud 50 %: placeholders, set by ear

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
enum AudioCmd : uint8_t { PLAY_LAUNCH = 1, CHIRP_UP = 2, CHIRP_DOWN = 3 };
QueueHandle_t audioQ;
volatile bool audioBusy = false;

static void writeMono(int16_t* mono, size_t n) {
  static int16_t frames[256 * 2];
  uint16_t g = gainQ8(sound, levels);
  for (size_t j = 0; j < n; j++) frames[2 * j] = frames[2 * j + 1] = applyGain(mono[j], g);
  size_t written;
  i2s_write(I2S_NUM_0, frames, n * 4, &written, portMAX_DELAY);
}

static void audioTask(void*) {
  static int16_t mono[256];
  for (;;) {
    uint8_t cmd;
    if (xQueueReceive(audioQ, &cmd, portMAX_DELAY) != pdTRUE) continue;
    audioBusy = true;
    if (cmd == PLAY_LAUNCH) {
      uint32_t n = wav.dataLen / 2;
      for (uint32_t i = 0; i < n; i += 256) {
        uint32_t k = n - i < 256 ? n - i : 256;
        memcpy(mono, wav.data + 2 * i, k * 2);   // embedded data may be unaligned
        writeMono(mono, k);
      }
    } else {   // a 90 ms chirp, higher going up; 8 ms fades so it doesn't click
      const float hz = cmd == CHIRP_UP ? 1760 : 1175;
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

static void showFlame(const ButtonOut& o, uint32_t now, float breathT0) {
  float t = now / 1000.0f;
  switch (o.mode) {
    case Mode::Launch:     flame.launch(t, o.t / 1000.0f, frameF); break;
    case Mode::Nightlight: flame.nightlight(frameF); break;
    case Mode::Idle:       flame.breathe(t - breathT0, frameF); break;
  }
  const float k = FLAME_CAP / 255.0f;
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
  ConsoleLevels c = consoleLevels(o.mode, o.t, now);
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

void setup() {
  Serial.begin(115200);
  pinMode(PIN_BTN, INPUT_PULLUP);   // CRT microswitch wired NO to GND: pressed = LOW
  pinMode(PIN_SW_A, INPUT_PULLUP);  // switch common to GND
  pinMode(PIN_SW_B, INPUT_PULLUP);

  prefs.begin("rocket", false);
  uint8_t saved = prefs.getUChar("snd", (uint8_t)Sound::Quiet);
  sound = saved <= 2 ? (Sound)saved : Sound::Quiet;

  flameStrip.begin();
  flameStrip.setBrightness(255);    // scaling is done in showFlame, by FLAME_CAP and the limit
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
  audioQ = xQueueCreate(4, 1);
  xTaskCreatePinnedToCore(audioTask, "audio", 4096, nullptr, 5, nullptr, 0);

  net::isBusy = [] { return controller.mode() == Mode::Launch; };
  net::statusLine = []() -> String { return String("Sound: ") + soundName(sound); };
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
    else if (c == '?') Serial.printf("mode %d, sound %s, cap %u, budget %.0f mA\n", (int)controller.mode(),
                                     soundName(sound), FLAME_CAP, LED_BUDGET_MA);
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
        uint8_t cmd = ev == SwitchEvent::StepUp ? CHIRP_UP : CHIRP_DOWN;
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
    uint8_t cmd = PLAY_LAUNCH;
    xQueueReset(audioQ);   // a pending chirp must not delay the countdown
    xQueueSend(audioQ, &cmd, 0);
    launchPeakMa = 0;
  }
  if (o.mode != lastMode) {
    if (lastMode == Mode::Launch) Serial.printf("launch done: LED peak ~%.0f mA (estimate)\n", launchPeakMa);
    Serial.printf("mode %s at %lu ms\n", o.mode == Mode::Launch ? "LAUNCH" : o.mode == Mode::Nightlight ? "NIGHTLIGHT" : "idle", now);
    if (o.mode == Mode::Idle) breathT0 = now / 1000.0f;   // the breath starts at its floor
    lastMode = o.mode;
  }

  net::loop(now);
  showFlame(o, now, breathT0);
  showConsole(o, now);
  delay(1);   // fast frames: the dim breathing's dither needs them (tools/led-test BREATHE)
}
