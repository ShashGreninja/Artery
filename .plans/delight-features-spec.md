# Artery: delight features spec

Date: 2026-12-31. Source: interview with the user. Items marked *(assumed)* were not asked and are my defaults.

## Goal

Artery works but looks too plain. Make it more delightful for people seeing a demo and for other Linux
users, through character, faster flow and calm reading, without losing its speed.

## Rules for every feature

- Launch time and empty-window memory stay within measurement noise. Nothing loads until first used, and the benchmark is re-run to prove it.
- No JavaScript and no C.
- Each feature is its own commit, with tests.

## Order, and what is protected first

1. **Runner and start page**
2. **Slash shortcuts and quick answers**
3. **Peek**
4. **Reader**
5. **Link hints** (least certain, cut first)
6. **Ready to share**

## Runner

- The feel of Chrome's dinosaur game with entirely original art: one button, speeds up, instant restart.
- A red blood cell with little legs runs along an artery wall. It jumps clots and ducks under drifting viruses. The wall pulses, faster as the run speeds up.
- Drawn natively in the current theme. Space or Up jumps, Down ducks, Escape leaves *(assumed)*. A click also jumps *(assumed)*.
- Best score saved on this computer only. Silent. Private windows save no score *(assumed)*.
- One game, done well, with its logic apart from drawing so another can be added.
- Start page: the cell stands still on a thin artery line under the search box. Space in the empty box starts it. Nothing moves, so no power is used.
- Also offered from the palette and when a page cannot load.
- No frames are drawn unless a game is running.

## Slash shortcuts

- `/yt cats` searches YouTube. Also Wikipedia, GitHub, Maps and others, plus the user's own from the settings file *(assumed)*.
- The panel says where the search will go before Enter.
- Text starting with `/` is still a file path unless its first word is a known shortcut followed by a space.

## Quick answers

- Maths, percentages, units, and time in major cities. Worked out on this computer; nothing is sent.
- The answer is the first row in the panel. Enter copies it.

## Peek

- Shift+click opens a link in a floating panel over the page. One at a time.
- Escape or a click outside closes it and frees its memory. Enter or a button makes it a tab without reloading. Links inside stay inside.
- Enter must still work in a form inside the panel, so it only promotes when the panel's bar has the focus *(assumed)*.

## Reader

- One key turns an article into a clean page in the current theme, with text size, width and minutes left to read. The same key leaves it.
- Pure Blood: WebKit gives the page's original HTML and Blood finds the article. Pages that build their text with scripts will not work; Artery says so and leaves the page alone.
- Everything taken from the page is escaped or rebuilt from a short list of allowed tags. No page scripts run in the reader.

## Link hints

- Ctrl+J labels every visible link; typing a label opens it. With Shift, in a background tab.
- Try a Blood library loaded into WebKit's page process. Test this early. If it does not work, or measurably slows pages, cut it and say why.

## Ready to share

- MIT licence, screenshots, a short demo recording and a post description. All local; the user pushes.
- Commits use the address the user chose. Making it public is fine with them.

## Done means

- All old and new tests pass on the final build, and features are seen working in the real window.
- Start-up and empty-window memory re-measured against the previous build.
- README covers the new features; the installed copy is updated.
