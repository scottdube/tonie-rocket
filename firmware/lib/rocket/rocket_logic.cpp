#include "rocket_logic.h"

namespace rocket {

// ---- LAUNCH button ----------------------------------------------------------------------
ButtonOut Controller::tick(bool raw, uint32_t now) {
  bool wasDown = stable_;
  if (raw != lastRaw_) {
    lastRaw_ = raw;
    rawChangedAt_ = now;
  } else if (raw != stable_ && now - rawChangedAt_ >= kDebounceMs) {
    stable_ = raw;
  }
  bool down = stable_;
  ButtonOut o;

  if (down && !wasDown) {
    pressArmed_ = (mode_ != Mode::Launch);   // presses during a launch are ignored
    pressStart_ = now;
  }
  if (down && pressArmed_ && mode_ == Mode::Idle && now - pressStart_ >= kHoldMs) {
    pressArmed_ = false;                     // the hold is used up: its release does nothing
    if (nightlightEnabled) {
      mode_ = Mode::Nightlight;
      modeStart_ = now;
    }
  }
  if (!down && wasDown && pressArmed_) {
    pressArmed_ = false;
    if (mode_ == Mode::Idle) {
      mode_ = Mode::Launch;
      modeStart_ = now;
      o.startLaunch = true;
    } else if (mode_ == Mode::Nightlight) {  // a press ends the nightlight
      mode_ = Mode::Idle;
      modeStart_ = now;
    }
  }

  uint32_t t = now - modeStart_;
  if (pendingStart_) {
    pendingStart_ = false;
    o.startLaunch = true;
  }
  if ((mode_ == Mode::Launch && t >= kLaunchEndMs) ||
      (mode_ == Mode::Nightlight && t >= nightlightMs)) {
    mode_ = Mode::Idle;
    modeStart_ = now;
    t = 0;
  }
  o.mode = mode_;
  o.t = t;
  return o;
}

void Controller::startLaunch(uint32_t now) {
  if (mode_ == Mode::Launch) return;
  mode_ = Mode::Launch;
  modeStart_ = now;
  pendingStart_ = true;
  pressArmed_ = false;   // a press already down when the page fired must not launch again
}

void Controller::stop(uint32_t now) {
  mode_ = Mode::Idle;
  modeStart_ = now;
  pendingStart_ = false;
  pressArmed_ = false;
}

// ---- Sound switch -----------------------------------------------------------------------
int SoundSwitch::step(Pin& p, bool raw, uint32_t now) {
  bool was = p.stable;
  if (raw != p.lastRaw) {
    p.lastRaw = raw;
    p.changedAt = now;
  } else if (raw != p.stable && now - p.changedAt >= kDebounceMs) {
    p.stable = raw;
  }
  if (p.stable && !was) {
    p.downAt = now;
    p.holdFired = false;
  }
  if (p.stable && !p.holdFired && now - p.downAt >= kSwitchHoldMs) {
    p.holdFired = true;
    return 2;
  }
  if (!p.stable && was && !p.holdFired && now - p.downAt < kFlickMaxMs) return 1;
  return 0;
}

SwitchEvent SoundSwitch::tick(bool upRaw, bool downRaw, uint32_t now) {
  int u = step(up_, upRaw, now);
  int d = step(down_, downRaw, now);
  if (u == 2) return SwitchEvent::HoldUp;
  if (d == 2) return SwitchEvent::HoldDown;
  if (u == 1) return SwitchEvent::StepUp;
  if (d == 1) return SwitchEvent::StepDown;
  return SwitchEvent::None;
}

Sound stepSound(Sound s, int dir) {
  int v = (int)s + (dir > 0 ? 1 : dir < 0 ? -1 : 0);
  if (v < 0) v = 0;
  if (v > 2) v = 2;
  return (Sound)v;
}

// ---- Volume -------------------------------------------------------------------------------
uint16_t gainQ8(Sound s, const Levels& lv) {
  uint8_t pct = s == Sound::Loud ? lv.loudPct : s == Sound::Quiet ? lv.quietPct : 0;
  if (pct > kGainCeilPct) pct = kGainCeilPct;
  return (uint16_t)((uint32_t)pct * 256 / 100);
}

int16_t applyGain(int16_t sample, uint16_t g) {
  int32_t v = ((int32_t)sample * g) / 256;
  if (v > 32767) v = 32767;
  if (v < -32768) v = -32768;
  return (int16_t)v;
}

// ---- LED current limit ----------------------------------------------------------------------
float estimateMa(const uint8_t* rgb, size_t leds) {
  uint32_t sum = 0;
  for (size_t i = 0; i < leds * 3; i++) sum += rgb[i];
  return kMaIdlePerLed * leds + kMaPerUnit * sum;
}

float limitScale(uint32_t sum, size_t leds, float budgetMa) {
  float avail = budgetMa - kMaIdlePerLed * leds;
  float need = kMaPerUnit * sum;
  if (need <= avail || need <= 0) return 1.0f;
  if (avail <= 0) return 0.0f;
  return avail / need;
}

}  // namespace rocket
