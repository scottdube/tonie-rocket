#pragma once
#include <stddef.h>
#include <stdint.h>

namespace rocket {

struct WavInfo {
  uint32_t sampleRate;
  uint16_t channels;
  uint16_t bits;
  const uint8_t* data;  // first sample; may be unaligned, read with memcpy
  uint32_t dataLen;     // bytes, clamped to what the buffer actually holds
};

// PCM RIFF/WAVE only. Walks the chunks, so a LIST/INFO chunk before "data" (ffmpeg writes one)
// is fine: a fixed 44-byte skip is not.
bool parseWav(const uint8_t* buf, size_t len, WavInfo& out);

}  // namespace rocket
