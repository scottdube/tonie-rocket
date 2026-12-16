"""Talk to the bench flame sketch: over Wi-Fi when the board is on the network, else USB serial.
Host: $FLAME_HOST, else .flame_host (gitignored, written after the first boot), else tonie-flame.local.
"""
import os, pathlib, re, urllib.parse, urllib.request

HERE = pathlib.Path(__file__).resolve().parent
PORT = "/dev/cu.usbmodem1101"


def host():
    if os.environ.get("FLAME_HOST"):
        return os.environ["FLAME_HOST"]
    f = HERE / ".flame_host"
    return f.read_text().strip() if f.exists() else "tonie-flame.local"


def token():
    h = (HERE / "src/wifi_secrets.h").read_text()
    return re.search(r'#define OTA_TOKEN "(.*)"', h).group(1)


def send(keys, timeout=3):
    """Send keys; return what the sketch printed. Network first, USB serial if that fails."""
    try:
        url = f"http://{host()}/k?c=" + urllib.parse.quote(keys, safe="")
        with urllib.request.urlopen(url, timeout=timeout) as r:
            return r.read().decode(errors="replace").strip()
    except OSError:
        if not os.path.exists(PORT):
            raise
        import serial, time
        with serial.Serial(PORT, 115200, timeout=0.3) as s:
            time.sleep(0.3); s.reset_input_buffer()
            s.write(keys.encode()); time.sleep(0.5)
            return s.read(4000).decode(errors="replace").strip()
