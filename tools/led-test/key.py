"""Send keys to the bench flame sketch, e.g.  python3 key.py l   (Wi-Fi, else USB)."""
import sys
from flamelink import send
print(send(sys.argv[1]))
