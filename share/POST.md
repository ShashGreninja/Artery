# Ready to post

## Short

Artery is a keyboard-first Linux browser written in Blood. It's about 1 MB on top of the system's WebKit, and opens 2.6x faster than Chrome on my laptop.

Ctrl+J labels every link so you can click by typing. Ctrl+E turns an article into a clean page. And there's a tiny blood cell that runs when you're offline.

## Longer

I made Artery, a small keyboard-first browser for Linux, written in Blood with no C and no JavaScript of its own.

- Opens in 165 ms, against 432 ms for Chrome and 780 ms for Firefox
- 57 MB with an empty window, because no web engine runs until you open a page
- Ctrl+J puts letters on links; type them to click
- Shift+click peeks at a link without leaving the page
- Ctrl+E is a reader written entirely in Blood
- /yt, /w and /gh search a site directly; sums, units and city times are answered as you type, offline
- Built-in ad and tracker blocking, four blood themes, and a little running game

Pages are drawn by WebKitGTK, so this is a new browser, not a new engine. It isn't the fastest at everything: Servo starts quicker, and Chrome opens a first page quicker. BENCHMARKS.md has the method and the losses.

## Before you post

- Attach `share/media/demo.mp4`. A bot plays the game in it, so don't present it as your own run.
- The numbers are from one laptop, on a hidden 60 Hz display.
- Avoid "the fastest browser", "faster than Rust browsers" and "its own engine": they aren't true.
- Your commits show your iitp.ac.in address to anyone who can see the repository.

To publish, make an empty repository on GitHub, then:

```sh
git remote add origin git@github.com:YOUR_NAME/artery.git
git push -u origin main
```
