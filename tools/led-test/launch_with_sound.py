"""Bench: start the flame's launch and play launch.wav on the Mac at the same moment.
Over Wi-Fi when the board is on the network (bench_net.h), else USB serial.
  python3 launch_with_sound.py
"""
import pathlib, subprocess, threading, time
from flamelink import send

wav = pathlib.Path(__file__).resolve().parents[2] / "sounds/firmware/launch.wav"
print(send("l"))
subprocess.run(["afplay", str(wav)])   # blocks for the 27 s clip
