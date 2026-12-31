# Ready to post

## Short

Artery is a keyboard-first Linux browser written in Blood. It's about 1 MB on top of the system's WebKit, and opens 3.6x as fast as Chrome on my laptop.

Press Ctrl+Space and type what a button says, and Enter presses it. Ctrl+J labels every link so you can click by typing. Ctrl+E turns an article into a clean page. And there's a tiny blood cell that runs when you're offline.

## Longer

I made Artery, a small keyboard-first browser for Linux, written in Blood with no C and no JavaScript of its own.

- Opens in 119 ms, against 427 ms for Chrome and 775 ms for Firefox
- 43 MB with an empty window, because no web engine runs until you open a page
- Ctrl+Space, then type a button's name and press Enter; a whole form without the mouse
- Ctrl+J puts letters on links; type them to click
- Shift+click peeks at a link without leaving the page
- Ctrl+E is a reader written entirely in Blood
- /yt, /w and /gh search a site directly; sums, units and city times are answered as you type, offline
- InCap (In Capillary) windows forget everything when they close, and sites must ask before using your camera or location
- Built-in ad and tracker blocking (YouTube is left alone so it keeps working), four blood themes, and a little running game

Pages are drawn by WebKitGTK, so this is a new browser, not a new engine. It isn't the fastest at everything: Servo starts quicker, and Chrome opens the first page of a session quicker. BENCHMARKS.md has the method and the losses.

## Before you post

- Attach `share/media/artery.mp4`. Its music was made for it, so there is nothing to license. The browser footage is real, but page loading waits are cut out the donor form was made for it, and a bot plays the game: say so if anyone asks.
- The video shows Wikipedia's "Artery" and "Heart" pages. Credit them where you post: "Wikipedia, CC BY-SA 4.0".
- The numbers are from one laptop, on a hidden 60 Hz display.
- Avoid "the fastest browser", "faster than Rust browsers" and "its own engine": they aren't true.
- Your commits show your iitp.ac.in address to anyone who can see the repository.
