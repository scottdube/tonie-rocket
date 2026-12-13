"""Fire the strip's launch and play launch.wav on the laptop at the same moment.
Run with PlatformIO's Python (has pyserial):
    ~/.platformio/penv/bin/python launch_with_sound.py [/dev/cu.usbmodemXXXX]
"""
import glob, pathlib, subprocess, sys, time
import serial

port = sys.argv[1] if len(sys.argv) > 1 else sorted(glob.glob('/dev/cu.usbmodem*'))[0]
wav = pathlib.Path(__file__).resolve().parents[2] / 'sounds' / 'firmware' / 'launch.wav'
s = serial.Serial(port, 115200, timeout=0.5)
time.sleep(0.3)
s.reset_input_buffer()
s.write(b'l')
subprocess.run(['afplay', str(wav)])
print(s.read(256).decode(errors='replace').strip())
