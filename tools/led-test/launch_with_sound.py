"""Bench: start the strip's launch and play launch.wav on the Mac at the same moment.
Run with PlatformIO's python (has pyserial):
  ~/.platformio/penv/bin/python launch_with_sound.py [port]
"""
import pathlib, subprocess, sys, time
import serial

port = sys.argv[1] if len(sys.argv) > 1 else "/dev/cu.usbmodem1101"
wav = pathlib.Path(__file__).resolve().parents[2] / "sounds/firmware/launch.wav"
s = serial.Serial(port, 115200, timeout=1)
time.sleep(0.3)
s.reset_input_buffer()
s.write(b"l")
subprocess.run(["afplay", str(wav)])   # blocks for the 27 s clip
print(s.read(400).decode(errors="replace").strip())
s.close()
