"""Put the bench Wi-Fi name and password into src/wifi_secrets.h (gitignored), keeping OTA_TOKEN.
  python3 tools/led-test/set_wifi.py       (asks; the password is not echoed)"""
import getpass, pathlib, re

f = pathlib.Path(__file__).resolve().parent / "src/wifi_secrets.h"
old = f.read_text() if f.exists() else ""
tok = re.search(r'#define OTA_TOKEN "(.*)"', old)
ssid = input("Wi-Fi name: ").strip()
pw = getpass.getpass("Wi-Fi password: ")
esc = lambda v: v.replace("\\", "\\\\").replace('"', '\\"')
f.write_text("// Bench Wi-Fi (set_wifi.py). GITIGNORED: never commit.\n"
             f'#define WIFI_SSID "{esc(ssid)}"\n#define WIFI_PASS "{esc(pw)}"\n'
             f'#define OTA_TOKEN "{tok.group(1) if tok else "bench"}"\n')
print(f"written {f}")
