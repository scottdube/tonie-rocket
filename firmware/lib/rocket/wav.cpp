#include "wav.h"
#include <string.h>

namespace rocket {

static uint32_t le32(const uint8_t* p) {
  return p[0] | p[1] << 8 | p[2] << 16 | (uint32_t)p[3] << 24;
}
static uint16_t le16(const uint8_t* p) { return p[0] | p[1] << 8; }

bool parseWav(const uint8_t* buf, size_t len, WavInfo& out) {
  if (len < 12 || memcmp(buf, "RIFF", 4) != 0 || memcmp(buf + 8, "WAVE", 4) != 0) return false;
  bool haveFmt = false;
  size_t pos = 12;
  while (pos + 8 <= len) {
    const uint8_t* id = buf + pos;
    uint32_t size = le32(buf + pos + 4);
    const uint8_t* body = buf + pos + 8;
    size_t avail = len - pos - 8;
    if (memcmp(id, "fmt ", 4) == 0) {
      if (size < 16 || avail < 16) return false;
      if (le16(body) != 1) return false;  // PCM only
      out.channels = le16(body + 2);
      out.sampleRate = le32(body + 4);
      out.bits = le16(body + 14);
      haveFmt = true;
    } else if (memcmp(id, "data", 4) == 0) {
      if (!haveFmt) return false;
      out.data = body;
      out.dataLen = size < avail ? size : (uint32_t)avail;
      return true;
    }
    pos += 8 + (size_t)size + (size & 1);
  }
  return false;
}

}  // namespace rocket
