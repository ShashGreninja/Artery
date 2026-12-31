# Benchmarks

Measured on 30 and 31 December 2026; launch, memory and size again after pressing by name was added. Lower is better everywhere. **Bold** is the best in each row.

| | Artery | Chrome 159 | Firefox 162 | Servo 0.9.0 |
| --- | ---: | ---: | ---: | ---: |
| Launch to first pixels, empty window | 119 ms | 427 ms | 775 ms | **87 ms** |
| Launch to a loaded local page | 430 ms | 371 ms | 1093 ms | **127 ms** |
| Typed address: Enter to a loaded local page | 205 ms | **49 ms** | 56 ms | not possible |
| Each page over a chain of 20 | **18 ms** | 24 ms | 34 ms | 52 ms |
| JavaScript: loops, sorting, maps | 349 ms | 453 ms | 276 ms | **267 ms** |
| JavaScript: rebuilding and measuring a page | 170 ms | **69 ms** | 79 ms | 216 ms |
| Memory, empty window | **43 MB** | 314 MB | 782 MB | 103 MB |
| Memory, five tabs loaded | **346 MB** | 397 MB | 804 MB | not possible |
| Size on disk | **1.2 MB** | 462 MB | 351 MB | 131 MB |

## Where Artery wins

- **Startup**, 3.6 times as fast as Chrome and 6.5 times as fast as Firefox.
- **Memory with an empty window**, about a seventh of Chrome's. The start page is drawn natively, so no web engine runs until you go somewhere.
- **Memory with five tabs.** Chrome's memory moves between sessions, for reasons not found: 397 to 517 MB with five tabs, and 314 to 472 MB with an
  empty window. The table shows the latest and lowest. Artery's 346 and 43 MB are below all of them.
- **Moving between pages**, against all three. Read the caveat below.
- **Size**, with an asterisk: Artery uses the system's WebKitGTK, about 123 MB, which other apps can share.

## Where it loses

- **Servo starts faster, and opens a first page far faster.** Servo's shell is a demonstration of a Rust engine rather than
  a full browser, but the numbers are what they are.
- **The first page you type.** Chrome and Firefox keep an engine running behind an empty window, so they need about 50 ms. Artery starts one as you
  type and needs 205 ms. That is the price of the 43 MB window. Later pages do not pay it.
- **Chrome opens a first page at launch a little faster.** Most of Artery's time there is WebKit starting its separate, sandboxed processes.
- **Page-changing JavaScript** runs at 2.5 times Chrome's time. That is WebKit's speed; nothing in Artery can change it.

## What made it faster

Medians against the build before, in random order: launch went from 168 to 121 ms and a first page from 455 to about 400 ms.

- **NVIDIA's driver is left out** when every screen hangs off another chip. This also saved about 17 MB.
- **GTK's own theme is read just after the first frame.** Artery styles that frame itself, so nothing moves. Only the window's shadow and
  rounded corners arrive a moment later.
- **WebKit starts while you type**, which took Enter to a loaded page from 313 to 214 ms.
- **A sleeping second graphics chip is woken while you type.** With it asleep, Enter to a loaded page went from 1616 to about 325 ms. When a page opens
  at launch there is no typing to hide behind, and the wake-up still costs over a second.

## What the later features cost

The runner, reader, link labels, Peek, shortcuts and answers were added after the first round of measurements. Against the build before them:

- **Launch:** no difference beyond the spread between runs.
- **Memory with an empty window:** 57.3 MB against 55.7 MB.
- **The library that finds links:** 202.0 MB with one page open, against 201.6 MB without it. Page launch took 447 ms, between the 440 and 457 ms of
  two identical copies without it.

History, clearing, permissions and InCap came later still: 141.3 ms to launch against 142.2 ms without them.

Pressing by name was compared with the build before it in mixed order: launch 120.4 ms against 120.7, a first page 396.9 ms against 397.6, page to page
17.9 ms against 17.8, an empty window 43.0 MB against 43.1, and five tabs 345.4 MB against 345.9. No real difference in any of them.

The blocking table is from the first round.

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
- Runs were interleaved: 10 for startup, 6 for the first page and typed addresses, 4 for browsing and JavaScript, 2 for memory. Values are medians;
  every run is in `bench/results/`.
- *First pixels* is the first image a browser hands to the display. It may be blank in any of them, and does not mean ready to use.
- *Each page* runs from one local page's load to the next, as a script on the page sees it. **Results fall on whole 60 Hz frames** (about 17, 33 and 50 ms), so this shows
  Artery needing one frame where others need two or three, not a finer difference. Real sites are dominated by the network.
- *Memory* is proportional set size summed over all of a browser's processes, counting shared memory once. A run counted only when all five
  tabs had really loaded. Artery loads a tab when it is first looked at, so each was visited. Servo takes only one address.
- *Typed address* opens an empty window, waits, types the address one key every 0.12 seconds, and times from Enter. Servo's address bar
  did not take the keys.
- Laptops with two graphics chips power one down after some seconds, and waking it takes over a second. The table was measured in quick
  succession, with it awake. The sleeping figures above are single runs, two for the new build.

These are from one laptop. The real 144 Hz screen was locked at the time, so nothing here was measured on it.

```sh
python3 tools/testbed.py serve &
python3 bench/bench.py start 10      # or page, typed, idle, browse, script, memory, size
```

Servo goes in `bench/rivals/servo`, unpacked from its
[releases](https://github.com/servo/servo/releases). `bench/blocking.py` needs a build of Artery that prints its load events.
