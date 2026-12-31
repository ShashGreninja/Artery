# Artery: press by name

Date: 2026-12-31. Source: interview with the user.

## Goal

Use web pages mostly from the keyboard. Press Ctrl+Space, type the name of a button such as "done", and press Enter.

## What the user decided

| Topic | Decision |
|---|---|
| Start | Ctrl+Space, also while the cursor is in a page's text box. Plain letters keep going to the page. |
| Finds | Everything you can press: buttons, links, tabs, menus, checkboxes, text boxes, dropdowns. Buttons rank before links. |
| First look | Page dims slightly, visible buttons get a thin outline, the likeliest is highlighted. Enter alone may be enough. |
| Matching | Start of any word in the name, ignoring case. Exact names first, then names that start with it, then other words. |
| Off screen | Matches in view first. If there are none, or you move past the last, the page scrolls to the next. |
| Arrows | By position on screen. Tab and Shift+Tab step through all matches in order. |
| Arrows when not searching | Scroll, as before. |
| Pressing | Only on Enter, never by itself, even with one match left. |
| After pressing | Closes. Shift+Enter presses and stays. Ctrl+Enter opens a link in a background tab. |
| Text boxes, dropdowns | Enter puts the cursor in the box. Dropdowns open. |
| Risky names | Delete, remove, pay, buy and similar are never highlighted before you type, and rank last among matches. Enter still presses them once highlighted. |
| Icon buttons | The highlight shows the button's name in a small tag, including names meant for screen readers. |
| No match | "Nothing called ..." and wait. Enter does nothing, Backspace edits, Escape leaves. |
| Embedded pages | Cookie banners, sign-in boxes and players: include if normal pages do not get slower. Otherwise leave out and say so. |
| Artery's own buttons | Not included. Ctrl+K covers them. |
| Shortcut sheet | Ctrl+/ shows every shortcut on one card. |
| Discovery | Mentioned under the start page's search box, in the palette and in the README. No pop-ups. |
| Publishing | Commit and install locally. Push only when the user says so. |
| Protect first | Pressing the right thing, on Google, YouTube, GitHub and ordinary forms. Embedded pages and extras are cut first. |

## Still in force from earlier rounds

- No C and no JavaScript of Artery's own.
- Nothing extra at launch: launch time, first page, page to page and empty-window memory stay within normal spread.
- Ctrl+J link labels stay as they are.
- Commits are authored by shaswat_2301ec26@iitp.ac.in, small and plainly worded.

## How it will work

- The page library (`src/page.blood`) already finds targets for Ctrl+J in a script world the page cannot tamper with.
  It gains a second question that also returns each target's size, kind and name, including targets out of view.
- Names come from, in order: `aria-label`, `aria-labelledby`, a field's label, visible text, the value of a submit
  button, placeholder, `title`, and the `alt` text of an image inside.
- Matching, ranking and movement are plain functions in a file of their own, with logic tests and no window needed.
- Outlines are drawn in Artery's layer over the page, so the page is not changed.

## Pressing the right thing

- The page may change between looking and pressing. Before pressing, the library checks that the same element is still
  there with the same name. If not, nothing is pressed, and Artery looks again.
- Something covered by a banner or dialog is not offered.
- Switched-off (disabled) controls are not offered.
- Scrolling, resizing, zooming or a page change refreshes or closes the search. A highlight never points at the wrong place.
- Keys typed during a search never reach the page.

## Known risks

- Pages may not let a script open a dropdown. If so, the dropdown gets focus and opens with Space or Down.
- Some sites ignore clicks made by scripts. They will be listed if found.
- Ctrl+Space can clash with online code editors and some input-language setups. The palette offers the same command.
- Controls that sites build from plain boxes, with no role or label, cannot be recognised.

## Done when

- Logic tests cover matching, ranking, risky names, and arrow and Tab movement.
- Window tests cover: a named button pressed from inside a text box, several matches with arrows, an off-screen match,
  Shift+Enter, Ctrl+Enter, a text box, a dropdown, an icon button, no match, a covered button, a disabled button, and a
  button that changes before Enter.
- Tried on Google, YouTube, GitHub and Wikipedia without signing in.
- All earlier tests still pass, and the benchmark compares the old and new builds in mixed order.
