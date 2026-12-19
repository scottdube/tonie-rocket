#include <unity.h>
#include <stdio.h>
#include <vector>
#include "wav.h"

using namespace rocket;

static std::vector<uint8_t> makeWav(bool withList, uint32_t samples) {
  std::vector<uint8_t> v;
  auto tag = [&](const char* s) { v.insert(v.end(), s, s + 4); };
  auto u32 = [&](uint32_t x) { for (int i = 0; i < 4; i++) v.push_back(x >> (8 * i)); };
  auto u16 = [&](uint16_t x) { v.push_back(x); v.push_back(x >> 8); };
  tag("RIFF"); u32(0); tag("WAVE");
  tag("fmt "); u32(16); u16(1); u16(1); u32(22050); u32(44100); u16(2); u16(16);
  if (withList) { tag("LIST"); u32(5); tag("INFO"); v.push_back('x'); v.push_back(0); }  // odd size + pad
  tag("data"); u32(samples * 2);
  for (uint32_t i = 0; i < samples; i++) u16((uint16_t)i);
  return v;
}

void setUp() {}
void tearDown() {}

void test_plain_header() {
  auto w = makeWav(false, 100); WavInfo i{};
  TEST_ASSERT_TRUE(parseWav(w.data(), w.size(), i));
  TEST_ASSERT_EQUAL_UINT32(22050, i.sampleRate);
  TEST_ASSERT_EQUAL_UINT16(1, i.channels);
  TEST_ASSERT_EQUAL_UINT16(16, i.bits);
  TEST_ASSERT_EQUAL_UINT32(200, i.dataLen);
  TEST_ASSERT_EQUAL_PTR(w.data() + 44, i.data);
}

void test_skips_odd_sized_list_chunk() {
  auto w = makeWav(true, 100); WavInfo i{};
  TEST_ASSERT_TRUE(parseWav(w.data(), w.size(), i));
  TEST_ASSERT_EQUAL_PTR(w.data() + 44 + 14, i.data);  // 8 header + 5 + 1 pad
  TEST_ASSERT_EQUAL_UINT8(1, i.data[2]);
}

void test_truncated_data_is_clamped() {
  auto w = makeWav(false, 100); w.resize(w.size() - 50); WavInfo i{};
  TEST_ASSERT_TRUE(parseWav(w.data(), w.size(), i));
  TEST_ASSERT_EQUAL_UINT32(150, i.dataLen);
}

void test_rejects_non_riff() {
  auto w = makeWav(false, 10); w[0] = 'X'; WavInfo i{};
  TEST_ASSERT_FALSE(parseWav(w.data(), w.size(), i));
}

void test_rejects_non_pcm() {
  auto w = makeWav(false, 10); w[20] = 3; WavInfo i{};  // format 3 = float
  TEST_ASSERT_FALSE(parseWav(w.data(), w.size(), i));
}

void test_real_launch_clip() {
  FILE* f = fopen("sounds/firmware/launch.wav", "rb");  // pio test runs from the project root
  TEST_ASSERT_NOT_NULL_MESSAGE(f, "run pio test from ~/code/tonie-rocket");
  std::vector<uint8_t> buf(2 * 1024 * 1024);
  size_t n = fread(buf.data(), 1, buf.size(), f); fclose(f);
  WavInfo i{};
  TEST_ASSERT_TRUE(parseWav(buf.data(), n, i));
  TEST_ASSERT_EQUAL_UINT32(22050, i.sampleRate);
  TEST_ASSERT_EQUAL_UINT16(1, i.channels);
  TEST_ASSERT_EQUAL_UINT16(16, i.bits);
  float seconds = i.dataLen / 2.0f / 22050.0f;
  TEST_ASSERT_FLOAT_WITHIN(0.1f, 27.0f, seconds);  // must match kLaunchEndMs
}

int main() {
  UNITY_BEGIN();
  RUN_TEST(test_plain_header);
  RUN_TEST(test_skips_odd_sized_list_chunk);
  RUN_TEST(test_truncated_data_is_clamped);
  RUN_TEST(test_rejects_non_riff);
  RUN_TEST(test_rejects_non_pcm);
  RUN_TEST(test_real_launch_clip);
  return UNITY_END();
}
