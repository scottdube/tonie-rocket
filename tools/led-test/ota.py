"""PlatformIO upload over Wi-Fi: POST firmware.bin to the board's /update (bench_net.h).
Used by the *-ota envs:  pio run -e full-ota -t upload"""
import subprocess, sys
from flamelink import host, token

fw = sys.argv[1]
url = f"http://{host()}/update?t={token()}"
print(f"OTA -> {host()}")
r = subprocess.run(["curl", "-sS", "--fail", "--max-time", "120", "-F", f"firmware=@{fw}", url],
                   capture_output=True, text=True)
print(r.stdout.strip() or r.stderr.strip())
sys.exit(r.returncode)
