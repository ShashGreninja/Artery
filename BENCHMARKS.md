# Benchmarks

Measured on 30 and 31 December 2026. Lower is better everywhere. **Bold** is the best in each row.

| | Artery | Chrome 159 | Firefox 162 | Servo 0.9.0 |
| --- | ---: | ---: | ---: | ---: |
| Launch to first pixels, empty window | 165 ms | 432 ms | 780 ms | **80 ms** |
| Launch to a loaded local page | 526 ms | 337 ms | 1099 ms | **132 ms** |
| The same, spare graphics chip asleep | 1739 ms | 1598 ms | 1090 ms | **131 ms** |
| Each page over a chain of 20 | **18 ms** | 32 ms | 35 ms | 51 ms |
| JavaScript: loops, sorting, maps | 350 ms | 454 ms | 277 ms | **264 ms** |
| JavaScript: rebuilding and measuring a page | 171 ms | **69 ms** | 77 ms | 214 ms |
| Memory, empty window | **57 MB** | 448 MB | 755 MB | 105 MB |
| Memory, five tabs loaded | **426 MB** | 514 MB | 811 MB | not possible |
| Size on disk | **1.0 MB** | 462 MB | 351 MB | 131 MB |

## Where Artery wins

- **Moving between pages**, against all three. Read the caveat below.
- **Memory with an empty window.** The start page is drawn natively, so no web engine runs until you go somewhere.
- **Startup**, 2.6 times as fast as Chrome and 4.7 times as fast as Firefox.
- **Size**, with an asterisk: Artery uses the system's WebKitGTK, about 123 MB, which other apps can share.

## Where it loses

- **Servo starts faster, and opens a first page far faster.** Servo's shell is a demonstration of a Rust engine rather than
  a full browser, but the numbers are what they are.
- **Chrome opens a first page faster.** Most of Artery's time there is WebKit starting its separate, sandboxed processes. Starting them
  before the window was drawn gained nothing (445 against 448 ms) and delayed the window by 130 ms, so that was dropped.
- **Memory with five tabs is too close to call against Chrome.** Chrome used 406 MB in one session and 514 MB in the next, for reasons not found, against 418 and 426 MB for Artery. Its empty window went from 319 to 448 MB too. WebKit gives each tab its own process. Artery puts unused tabs to sleep
  after 20 minutes, which this test does not show.
- **Page-changing JavaScript** runs at 2.5 times Chrome's time. That is WebKit's speed; nothing in Artery can change it.

## What the later features cost

The runner, reader, link labels, Peek, shortcuts and answers were added after the first round of measurements. Against the build before them:

- **Launch:** no difference beyond the spread between runs.
- **Memory with an empty window:** 57.3 MB against 55.7 MB.
- **The library that finds links:** 202.0 MB with one page open, against 201.6 MB without it. Page launch took 447 ms, between the 440 and 457 ms of
  two identical copies without it.

The JavaScript rows, the sleeping-chip row and the blocking table are from the first round.

## Blocking on and off

Real sites in Artery, new profile each time, median of four loads. "Finished" is when WebKit says the page is complete.

| | Blocking on | Blocking off |
| --- | ---: | ---: |
| independent.co.uk | **1.7 s**, 384 MB | 10.0 s, 650 MB |
| theguardian.com | 1.5 s, 401 MB | 1.4 s, 396 MB |
| dailymail.co.uk | 9.9 s, 191 MB | 9.9 s, 192 MB |

One site is six times as fast; the other two show no real difference. Rivals were not measured here, so
this says nothing about Artery against Chrome with an ad blocker.

## How it was measured

Intel laptop with Intel and NVIDIA graphics, on mains power, Fedora 45, WebKitGTK 2.54. Everything ran on a private headless
display at 1280x800 and 60 Hz, made by `tools/testbed.py`, never two tests at once.

- Each browser had its own new profile and one unmeasured launch first. Program files were already in the disk cache, so these are not
  first-launch-after-boot times.
- Runs were interleaved: 10 for startup, 7 for the first page, 5 for browsing and JavaScript, 3 for memory and the sleeping chip. Values are medians;
  every run is in `bench/results/`.
- *First pixels* is the first image a browser hands to the display. It may be blank in any of them, and does not mean ready to use.
- *Each page* runs from one local page's load to the next, as a script on the page sees it. **Results fall on whole 60 Hz frames** (about 17, 33 and 50 ms), so this shows
  Artery needing one frame where others need two or three, not a finer difference. Real sites are dominated by the network.
- *Memory* is proportional set size summed over all of a browser's processes, counting shared memory once. A run counted only when all five
  tabs had really loaded. Artery loads a tab when it is first looked at, so each was visited. Servo takes only one address.
- *Spare graphics chip asleep*: laptops with two chips power one down after some seconds. Artery (through WebKit) and Chrome wake it when a page
  opens, which takes over a second. The README has a way around it. In all other rows it was held awake.

These are from one laptop. The real 144 Hz screen was locked at the time, so nothing here was measured on it.

```sh
python3 tools/testbed.py serve &
python3 bench/bench.py start 10      # or page, idle, browse, script, memory, size
```

Servo goes in `bench/rivals/servo`, unpacked from its
[releases](https://github.com/servo/servo/releases). `bench/blocking.py` needs a build of Artery that prints its load events.
