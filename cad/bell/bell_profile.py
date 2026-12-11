"""Nozzle-bell deck housing: profile + to-scale proposal drawing (2026-12-11).

The bell's walls bow OUTWARD (Scott, from the J-2 drawing): they flare fast below the throat,
then run nearly straight to the exit. Cubic Bezier in (r, h), h measured DOWN from the deck.
Run: python3 bell_profile.py  -> prints key numbers, writes bell_proposal.svg
"""
import math

TOP_Y, EXIT_Y = 80.0, -27.0      # deck underside; exit 27 below the plate bottom (Scott 2026-12-11: "bigger";
                                 # fatter AND longer). The flame drops 30 to stay under it (was EXIT_Y 3).
AXIS_Z = -76.0                   # bell axis; the plate (z -1.9) limits the back, see bell_geometry.py check
R_THROAT, R_EXIT = 50.0, 70.0     # was 42 / 64. 55/68 with scaled handles made a waist (r fell below the
                                 # mid-height bulge then rose): keep r growing all the way down
A0, A1 = 45.0, 8.0               # wall angle from vertical at the throat / at the exit (deg); 45 = printable
H = TOP_Y - EXIT_Y

def bez(t, p):
    u = 1 - t
    return tuple(u**3*a + 3*u*u*t*b + 3*u*t*t*c + t**3*d for a, b, c, d in zip(*p))

a, b = 25.0, 40.0                 # Bezier handle lengths at throat / exit (was 25, 30 on the 77 mm bell)
P = [(R_THROAT, 0.0),
     (R_THROAT + a*math.sin(math.radians(A0)), a*math.cos(math.radians(A0))),
     (R_EXIT - b*math.sin(math.radians(A1)), H - b*math.cos(math.radians(A1))),
     (R_EXIT, H)]
prof = [bez(i/60, P) for i in range(61)]          # (r, h)

def r_at(h):
    return min(prof, key=lambda q: abs(q[1]-h))[0]

if __name__ == "__main__":
    for h in (0, 10, 20, 40, 60, 80, H):
        print(f"h {h:4.0f} (y {TOP_Y-h:5.1f}): r {r_at(h):5.1f}")
    vol = sum(math.pi*((prof[i][0]+prof[i+1][0])/2)**2*(prof[i+1][1]-prof[i][1]) for i in range(60))
    print(f"inside volume ~{vol/1000:.0f} cm3 (outer surface)")
    # drawing
    S, W = 2.2, 1300
    def sx(x, ox): return ox + x*S
    def sy(y): return 40 + (150 - y)*S
    out = [f'<svg viewBox="0 0 {W} 680" xmlns="http://www.w3.org/2000/svg" font-family="sans-serif" font-size="14">']
    def poly(pts, ox, **kw):
        a = " ".join(f"{sx(x,ox):.1f},{sy(y):.1f}" for x, y in pts)
        st = " ".join(f'{k.replace("_","-")}="{v}"' for k, v in kw.items())
        out.append(f'<polygon points="{a}" {st}/>')
    def line(x1,y1,x2,y2,ox,**kw):
        st = " ".join(f'{k.replace("_","-")}="{v}"' for k, v in kw.items())
        out.append(f'<line x1="{sx(x1,ox):.1f}" y1="{sy(y1):.1f}" x2="{sx(x2,ox):.1f}" y2="{sy(y2):.1f}" {st}/>')
    def text(x,y,s,ox,**kw):
        st = " ".join(f'{k.replace("_","-")}="{v}"' for k, v in kw.items())
        out.append(f'<text x="{sx(x,ox):.1f}" y="{sy(y):.1f}" {st}>{s}</text>')
    steel, bell, fl = 'fill="#555"', "#e9e4d8", "#f2a65a"
    # FRONT VIEW (x horizontal)
    OF = 360
    text(-127, 140, "FRONT", OF, font_weight="bold")
    poly([(-127,150),(127,150),(127,0),(-127,0)], OF, fill="#f4f4f4", stroke="#999")       # plate body (schematic)
    poly([(-120,81.5),(120,81.5),(120,6.5),(118.5,6.5),(118.5,80),(-118.5,80),(-118.5,6.5),(-120,6.5)], OF, fill="#555")
    poly([(-100,0),(100,0),(60,-120),(0,-220),(-60,-120)], OF, fill=fl, opacity="0.6")    # flame (schematic)
    bp = [(-r, TOP_Y-h) for r, h in prof] + [(r, TOP_Y-h) for r, h in reversed(prof)]
    poly(bp, OF, fill=bell, stroke="#333", stroke_width="1.5")
    out.append(f'<circle cx="{sx(0,OF)}" cy="{sy(40)}" r="{30*S}" fill="#f5d23c" stroke="#333"/>')
    text(-22, 38, "LAUNCH", OF, font_size="13")
    poly([(-60,135),(60,135),(60,81.5),(-60,81.5)], OF, fill="none", stroke="#888", stroke_dasharray="6 4")
    text(-50, 110, "Toniebox 120", OF, fill="#888")
    for xx in (-R_THROAT, R_THROAT):
        pass
    text(-R_EXIT, -8, f"exit Ø{2*R_EXIT:.0f}", OF)
    text(-R_THROAT-55, 92, f"throat Ø{2*R_THROAT:.0f}", OF)
    # SIDE VIEW (z horizontal, wall on the left: draw -z to the right)
    OS = 820
    text(0, 140, "SIDE (wall on the left)", OS, font_weight="bold")
    def Z(z): return -z
    poly([(Z(0),150),(Z(-1.9),150),(Z(-1.9),0),(Z(0),0)], OS, fill="#999")               # plate
    poly([(Z(-1.9),81.5),(Z(-141.9),81.5),(Z(-141.9),66.5),(Z(-1.9),6.5)], OS, fill="#bbb", stroke="#555")  # gantry side
    poly([(Z(-1.9),81.5),(Z(-141.9),81.5),(Z(-141.9),80),(Z(-1.9),80)], OS, fill="#555")
    poly([(Z(-10),0),(Z(-18),-10),(Z(-18),-200),(Z(-10),-220),(Z(14),-220),(Z(14),0)], OS, fill=fl, opacity="0.6")
    poly([(Z(0),48),(Z(14),48),(Z(14),0),(Z(0),0)], OS, fill=fl, opacity="0.35")         # flame tab behind plate
    sp = [(Z(AXIS_Z+r), TOP_Y-h) for r, h in prof] + [(Z(AXIS_Z-r), TOP_Y-h) for r, h in reversed(prof)]
    poly(sp, OS, fill=bell, stroke="#333", stroke_width="1.5")
    # button facet on the front of the bell, between h 8 and h 72
    h1, h2 = 8, 72
    f1, f2 = (Z(AXIS_Z - r_at(h1)), TOP_Y-h1), (Z(AXIS_Z - r_at(h2)), TOP_Y-h2)
    line(*f1, *f2, OS, stroke="#f5d23c", stroke_width="7")
    # umbilical: bell back to plate, carries the 9 V lead from a plate hole below the deck
    zb = AXIS_Z + r_at(30)
    poly([(Z(-1.9),62),(Z(zb-3),62),(Z(zb-3),38),(Z(-1.9),38)], OS, fill="#cfc8b6", stroke="#333")
    text(Z(-1.9)+2, 33, "umbilical", OS, font_size="12")
    poly([(Z(AXIS_Z+R_EXIT-4),EXIT_Y+6),(Z(AXIS_Z-R_EXIT+4),EXIT_Y+6),(Z(AXIS_Z-R_EXIT+4),EXIT_Y),(Z(AXIS_Z+R_EXIT-4),EXIT_Y)], OS, fill="#8a8")
    text(Z(AXIS_Z)-60, -14, "floor disc: speaker + switch", OS, font_size="12")
    text(Z(-141.9)-10, 72, "deck", OS, font_size="12")
    # scale bar
    line(-127,-110,-77,-110,OF,stroke="#000",stroke_width="2"); text(-127,-122,"50 mm",OF)
    out.append("</svg>")
    open("bell_proposal.svg","w").write("\n".join(out))
    print("wrote bell_proposal.svg")
