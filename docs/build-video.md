# Build film: outline and draft script

**DRAFT, started 2026-12-15.** This is the long-form film that tells the whole build. The step clips
listed in `docs/videos.md` (the nozzle timelapse, the plasma cuts) stay as they are.

**Storyboard (2026-12-16):** private Claude page "Tonie Rocket build film storyboard",
https://claude.ai/artifact/1ogmqbJdNFVZJr8B7bWHkG (slug `0684b975-0d87-4c6b-bcc1-3dc8fecbe375`), built from
`~/code/docs/templates/video-storyboard/`. 60 shots R01–R60 in script order, 14 sessions (0 = in hand, 23
shots, ticked in its db `shots/<id>` on publish). Source and thumbnails live outside this repo in
`~/Movies/Tonie Rocket/storyboard/` (shop photos; republish with publish_files from there, then
declare `db: {}` only if a publish drops it). **When a shot lands, tick `shots/<id>` the same turn.**
The card text is this script split into shots; change the script here first, then the page.

**Shooting deadline (Scott, 2026-12-16): every shot is in by Sat 2027-01-02; he leaves SLN for LRD on
Sun 1-3.** The storyboard sessions were reordered and dated that day so the ones that need the shop or the
rocket come first, in build order: bench close-ups Thu 12-17; steel day (fifth shelf, shelves blasted and
bent, top bracket) Thu 12-17 to Fri 12-18; prints as they come, by Mon 12-21; the whole flame in the dark
Sat 12-19 (tools/led-test, no firmware needed); paint Sat 12-19 to Tue 12-22; assembly Sun 12-27 to Mon
12-28; **hero launch Tue 12-29**, with 12-30 to 1-2 free for a reshoot. Screen recordings, both narration
reads and the edit-built pieces need only the laptop or a mic and move to LRD. What the dates lean on, none
of it done on 12-16: primer and 2K bought by Fri 12-18, the firmware session started by Fri 12-18, the
carrier board milled (blanks ordered 12-13), and a Toniebox with Tonies at SLN for 12-17. No time was set
aside on 12-24 and 12-25; that was not asked.

**The film and the build are on two different timelines (Scott, 2026-12-17).** The build is a Christmas gift,
finished by Tue 12-22, Wed 12-23 at the latest (`docs/todo.md` section 0); the dates above are film dates only
and no longer say when the build gets there. Open: the assembly (12-27/28) and hero launch (12-29) sessions
fall after the rocket is due to leave SLN, so where those are shot is Scott's to say (asked 2026-12-17).
Paint: the SprayMax 2K Topcoat TDS gives touch dry ~3 h and polishable ~1 day, not the ~5 days assumed here.

**Cards (session 1), made 2026-12-16, waiting on Scott's yes to the look:** `tools/film_cards.py` renders
R03 title, R07–R09 rule cards, R38 waveform (launch.wav: STS-26 voice in white, the STS-131 roar in orange
from 8.0 s), R39 NASA photo and R58 GitHub card as 3840 × 2160 PNGs through headless Chrome (Avenir Next
Condensed, near-black, flame orange #ff6b1a). Output in `~/Movies/Tonie Rocket/plasma-cut/media/cards/`,
imported into the FilmCraft bin **Cards** with the uncropped NASA original. Photo: NASA EC88-0197-1,
"Liftoff of STS-26", images.nasa.gov, public domain, credited on the card; kept in `media/nasa/` with
s26-s-030 (the wider pad view across the water, not used). Checked 2026-12-16 against NASA: STS-26 =
Discovery, 29 Sep 1988, first flight after Challenger; STS-131 = Discovery, 5 Apr 2010. The GitHub
address loads signed out.

**Why make it (Scott, 2026-12-15):** to show what we can do and what is possible, and to get other people
to go out and build.

**Rules for anything public:** use "my grandson", never his name. No house, no town, no house video.
US spelling. Personal channel, project playlist (`docs/videos.md`).

## The idea in one line

*A picture on a screen became a steel rocket that launches. I'm not an engineer. Every step is something
you can learn, and none of it went right the first time.*

The film has three threads:

1. **Picture → model → steel.** The same rocket at each stage: the Grok render, the Fusion model, the
   cut plate, the finished rocket. Dissolves between them are the film's visual signature.
2. **Coupon first.** This build is full of small test pieces: the gantry coupon, the four flame tiles,
   the LAUNCH letter coupons, the drill jigs, the binder test print. This is the practical lesson the
   film teaches: try it small, fail cheap, then cut the real part. The failures are told on purpose
   (they're listed in Segment 4).
3. **A partner at the keyboard** (decision A: shown as a partner, Scott 2026-12-15). Claude modeled in Fusion, generated the boards
   in KiCad, found and trimmed the NASA audio, and kept the record (285 commits from 12-09 to 12-15).
   Scott made every call. Showing that is what "show what's possible" means in 2026.

## Format (proposal)

| Piece | Length | Where |
|---|---|---|
| **Main film** | 8–9 min | Personal channel, top of the project playlist |
| **Short** (vertical) | 45–60 s | Hook launch → plasma → print → LEDs → launch; "files are free, link in description" |
| Step clips | as made | Already in the playlist; the main film links to them |

**Release:** after the rocket is delivered and working. No date assumed.

## Outline

Times are targets. VO is read at about 150 words a minute; nat-sound stretches (plasma, launch) are
counted separately.

| # | Segment | Time | Picture | Have / need |
|---|---|---|---|---|
| 0 | Cold open: LAUNCH | 0:00–0:35 | Dark shop, finger on LAUNCH, countdown, flame, roar | **need** (final assembly) |
| 1 | Why | 0:35–1:20 | Toniebox + Tonies on a bench, the 3 rules as cards | need (stills are cheap) |
| 2 | Picture to plan | 1:20–2:40 | Grok renders v1 (rejected) and v2, Fusion turntable, half-moon shelf, J-2 bell | **have** renders; need screen recordings |
| 3 | Steel | 2:40–4:10 | Plasma cut, gantry coupon, deburr, blast, brake | **have** plasma IMG_5065/5070, stills 5064/5071/5072/5074; need blast + brake |
| 4 | Printing and the coupons | 4:10–5:40 | Nozzle timelapse, LAUNCH failures → coupons → win, flame tiles, reprints | **have** most (see list) |
| 5 | Sound, light, brain | 5:40–7:00 | NASA clip, flame strips, bus board on the Tormach, bench launch | **have** bench launch video, lit-flame stills, mill stills + Live clips; need first full flame |
| 6 | Paint and assembly | 7:00–7:50 | Primer, 2K, mask peel, edge trim, bolting up, hanging | **all need** (not done yet) |
| 7 | Launch and the message | 7:50–9:00 | Full 27 s launch, nat sound, then the close | need |

## Draft script

Scott's voice, first person. *[Brackets]* are picture or sound notes. Lines marked **(A)** are the partner
thread (decision A, kept). Lines marked **(fill)** wait on something that hasn't happened.

### 0. Cold open (≈20 words of VO)

*[Black. A finger comes into frame and presses the glowing LAUNCH button. The rocket's own speaker:
"Three, two, one, zero, and lift off!" The flame goes white, then orange up the middle, and the roar
comes in. Let it run 8–10 s, then cut hard to black.]*

> **(fill)** [N] days ago, this was a picture on my screen. Here's how it got off the ground.

*[Title: TONIE ROCKET]*

### 1. Why (≈95 words)

> My grandson is three and a half, and he loves his Toniebox. You set a little figure on top and it
> plays his story. The trouble is, the figures end up everywhere.
>
> So I wanted to build him a place for them. He likes rockets, so it was going to be a rocket.
>
> I gave myself three rules. It has to work on its own: no app, no Wi-Fi, just plug it in. It has to be
> safe for a three-year-old: no sharp edges, and he can't pull it off the wall. And it has to hold the
> box and every one of his Tonies.

*[The rules come up as three cards, one at a time.]*

### 2. Picture to plan (≈150 words)

> I started from a plywood rocket shelf I found online, and asked an AI image tool to draw my version.
> The first one came back as a round 3-D rocket. Not what I meant. I wanted a flat rocket with shelves
> sticking off it. Second try, that was it.
>
> **(A)** Then it went into Fusion, and here's the part I want you to see. I designed this with Claude,
> an AI assistant, working right alongside me. I'd say what I wanted, like "make the shelves a half
> moon, this is a rocket," and it would model it, check the fit, and write down why. I made the calls.
> It did a lot of the clicking, and it never forgot a decision.
>
> Under the deck is the nozzle. I drew its shape from the J-2 engine, the one on the upper stages of
> the Saturn V. It hides everything: the brain, the amplifier, the speaker, and the charger for the
> Toniebox.

*[Dissolve: render v2 → Fusion front view (`cad/out/assembly-front.png`) → the cut plate.
Screen recording: the shelf changing from a rectangle to the half moon.]*

### 3. Steel (≈135 words + 8 s plasma sound)

> The rocket is 14-gauge steel. The plate and the launch deck both came out of one sheet I had on the
> rack, cut on the plasma table.

*[Plasma nat sound, 6–8 s, close on the torch.]*

> Before the real deck, I cut a test piece, a coupon, of just the lattice side. Thin webs of steel can
> warp or burn away. A coupon costs ten minutes and some scrap. Getting it wrong costs the sheet. You'll
> hear "coupon" a lot in this video.
>
> Then deburr, bead blast and bend. The shelves bolt on instead of welding, so the body can be painted
> white and the shelves black, with no masking around welds. And the bolt heads under each shelf read
> as rivets.
>
> One mistake: I nested the shelves on one sheet and it only held four. I need five. Count twice.

### 4. Printing and the coupons (≈170 words)

> Everything that isn't steel is 3-D printed. The nozzle took about eight hours.

*[Nozzle timelapse, 30 s compressed to ~5 s.]*

> The LAUNCH button fought me. I wanted the letters to glow. On the first try the white letters were so
> thick they blocked the light, and the red plastic around them glowed instead. So: coupons. Thin white
> letters were better. Thin letters with a black core behind the red: that's the one.

*[`launch-mockup-full-letters-lit.jpg` → `launch-coupon-thin-letters-lit.jpg` →
`launch-coupon-black-core-lit-1.jpg`, with a ✗ ✗ ✓ beside each.]*

> The flame is clear plastic over 109 LEDs, and the trick is making it glow instead of showing a row of
> dots. I printed four test tiles and held each one over a strip of lights. Tile two won.
>
> Not every test passes. The charger post came out too loose and the plug sat two millimeters low.
> Reprint. The little NASA binder that hides the light sensor: the window sagged. Reprint. That's
> normal. That's the job.

### 5. Sound, light, brain (≈160 words)

> NASA puts its launch audio in the public domain. **(A)** Claude can't hear, so it pulled eight
> launches and built me a page that plays each one with its words on screen. I picked by ear, and this
> is the one.

*[Play from `sounds/firmware/launch.wav`: "…Americans return to space as Discovery clears the
tower."]*

> That's Discovery in 1988, the first shuttle to fly after Challenger. Under it is the roar from a
> later Discovery launch. The first time I heard the two together, I got goosebumps.
>
> The flame is 109 LEDs that can each be set to any color, laid into a printed backer. To get power to
> them I milled a little circuit board on my Tormach, scraping the copper away with a tiny cutter. It
> came out good on the first cut.
>
> The brain is an ESP32 board about the size of a postage stamp. It plays the sound and runs the flame
> in time with it: white venting during the countdown, the flame lights on "one," it roars, and then it
> settles to a soft blue glow.
>
> **(A)** To make the flame light right on "one," Claude measured where each word of the countdown falls
> in the recording, to a twentieth of a second.

*[IMG_5087: the bench launch on run C, 38 s, 12-13. Then the lit flame under its cover, IMG_5094–5097
(Live clips move). The mill: IMG_5098–5100 cutting, 5101–5103 the board, 5104–5105 in the backer.]*

### 6. Paint and assembly (≈60 words, write after the shoot)

> **(fill)** Self-etching primer, then 2K white on the body. Mask it, and the nose and fins go red. The
> shelves and the deck are black. A rubber edge goes all the way around, so there's no steel edge for a
> little head to find. Then it all bolts together.

*[The mask peel off the red nose is the shot to get in this segment.]*

### 7. Launch and the message (≈130 words + 27 s launch)

*[The full launch, locked off, nat sound from the rocket's own speaker. No VO over it.]*

> I'm not an engineer. I never had a day of engineering school. What I have is a shop, a reason to
> build, and the habit of cutting a test piece before the real one.
>
> Every skill in this build, plasma, printing, soldering, a little code, is one you can pick up one
> project at a time. **(A)** And these days you don't have to figure it all out alone.
>
> Everything for this rocket is free on GitHub: the CAD, the circuit boards, the code and the sound.
> The link is below.
>
> So what are you going to build? Go make something for somebody you love.

*[End card: picture → model → steel → finished, four frames in a row. **(fill)** One true line from
delivery day if there is one; leave it out if there isn't.]*

## Media in hand (2026-12-15)

FilmCraft project `~/Movies/Tonie Rocket/plasma-cut/` (outside this repo, never commit footage here):

- *Plasma video*: IMG_5065 (3:07) and IMG_5070 (2:55), 4K30, both 12-11.
- *Rocket stills*: IMG_5064 blank on the table, 5071 deck/gantry, 5072 plate, 5074 plate cleaned.
- *LAUNCH button*: IMG_5082–5086, printed console lit and unlit.
- *Print timelapses*: the nozzle (30 s) plus four short ones from 12-14 and 12-15 (2–5 s each);
  **which part each one shows is still to be identified.**
- **Photos, 12-12 to 12-15** (Scott: "in photos"; found 2026-12-15). Unmodified originals, with each
  Live Photo's 1.5–3 s clip, are copied into `media/photos-1212-1215/` beside the FilmCraft project.
  They are not imported into a bin yet:
  - IMG_5078–5080 (12-12): **wide shots of the SLN shop**, an establishing shot for segment 1 or 3.
  - IMG_5081 (12-12): the amp on its sockets on perfboard.
  - **IMG_5087.MOV (12-13 14:00, 38 s, has audio):** run C of the flame on the bench, the launch effect
    synced to `launch.wav` (matches commit "launch synced to launch.wav", 13:59). Segment 5.
  - IMG_5088–5089 (12-13): pressing the LED strip into the backer. IMG_5090: the backer from behind with
    the strip. IMG_5091: the desk at the time of the diffusion coupon tests (what it shows is unclear).
  - IMG_5093 (12-14): the H2D screen while the charger boss prints ("15 min left"). Good for the
    reprint beat in segment 4.
  - **IMG_5094–5097 (12-14 16:04): the flame lit under its clear cover.** Orange/red, then
    yellow/white: the idle looks (commit "six idle flame looks", 16:03).
  - **IMG_5098–5105 (12-15): the bus board.** The Tormach cutting it (5098–5099), PathPilot (5100), the
    board on the blank (5101), cut free (5102), on a ruler (5103), laid in the backer with the strip
    (5104–5105).
  - IMG_5107 (12-15 18:01): the left + centre walk test, every run lit in color.
  - The other photos from those days are personal and stay out of the film.
- In this repo: the Grok renders, CAD renders (`cad/out/*.png`), KiCad 3D views, LAUNCH coupon photos,
  bench photos (`docs/reference/`), and `sounds/firmware/launch.wav` (NASA, public domain).

## Still to film, as the build goes

Each line goes with an open item in `docs/todo.md`. Phone on a tripod, locked off, 4K30. Record no
narration while shooting; VO is recorded later (template rule).

| When | Shot | Segment |
|---|---|---|
| Fifth shelf cut | Plasma from a second angle; a close-up on the torch | 3 |
| Shelves deburr/blast | Glove-port view through the blast cabinet window | 3 |
| Shelves bend | The brake fold from the side, one shelf | 3 |
| Top bracket | Plug weld, a close-up through a welding filter if there's a way | 3 |
| Deck holes | Drilling through the printed jig | 4 |
| Console print | H2D timelapse of the 10-object LAUNCH console (timelapse on) | 4 |
| Binder reprint | H2D timelapse | 4 |
| **Carrier board mill** | Tormach isolation pass, phone on a magnetic arm; the finished board in hand | 5 |
| Flame wiring | Macro: strips into the backer, solder joints, the bus board | 5 |
| First full flame | All 109 LEDs in a dark shop, idle then launch (the bench clip IMG_5087 is run C only) | 5 |
| Firmware | Phone screen recording of the rocket's hotspot settings page | 5 |
| Paint | Primer, 2K, **mask peel on the red nose**, edge trim going on | 6 |
| Assembly | Shelves bolting on, rocket on a shop wall, Toniebox on the deck, Tonies along the arcs | 6 |
| **Hero launch** | Dark shop, locked off, full 27 s, the rocket's own sound recorded live (the one exception to "no live sound") | 0, 7 |
| Screen **(A)** | Claude at work in Fusion: Scott asks, the shelf turns into the half moon | 2 |
| Screen **(A)** | The NASA listening page (`sounds/nasa/index.html`) playing a clip with its words | 5 |
| Screen **(A)** | KiCad 3D board view; the milled board in hand beside it | 5 |
| Screen **(A)** | Scroll of the repo's commit list and `docs/TRAPS.md`: everything written down | 2 or 7 |

**Recording Claude on screen (A):** the screen recordings have to be of real work, not staged. Record
during the next real design step. Before recording, collapse the app's sidebar, because the session list
shows other projects. Keep email addresses and street addresses out of frame (a private 192.168.x.x
address on screen is fine). Record silently and voice it later, like every other shot.

## Decisions for Scott

- ~~**A. How much of Claude goes on screen?**~~ **Decided 2026-12-15 (Scott): shown as a partner.**
  The lines marked (A) stay, and the four screen shots are on the to-film list. Rejected: one mention in
  Segment 2, and leaving it out.
- **B–D taken as proposed on 2026-12-16**, when Scott answered the question "take the proposals for ending,
  voice and length, and build the storyboard?" with "build the storyboard". He can still change any of them.
  - **B. The ending without his house:** the hero launch in the shop, then one text line from delivery day
    only if there is a true one. Not taken: a small hand pressing LAUNCH, filmed at SLN (only if he is
    ever there).
  - **C. Voice:** Scott's own, a practice read (storyboard session 11, at LRD since 12-16) and the final read on
    the good mic after a rough cut (session 13).
  - **D. Length:** 8–9 min main film (the storyboard adds up to 8:16) plus a 45–60 s Short cut from R01,
    R19, R27, R40, R45, R55 and the R58 card, with no extra shooting.

## Facts to check before the final read

- "[N] days": count from 2026-12-09 (spec) to the day of the hero launch.
- STS-26 (1988, first flight after Challenger) and STS-131 (Discovery) are from general knowledge; check
  against the NASA page in `sounds/README.md`.
- "Eight hours" for the nozzle (Scott, from `docs/videos.md`); "109 LEDs" is the count since 12-15.
- "I never had a day of engineering school" paraphrases Scott (2026-11-16); he signs off on that line in
  his own words.
