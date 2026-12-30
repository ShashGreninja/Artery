# Artery: browser spec

Date: 2026-12-30. Source: interview with the user. Items marked *(assumed)* were not asked and are my defaults.

## Goal

A stripped-down, fast Linux desktop browser written in Blood (`anomalyco/blood`), with elegant blood-inspired themes. It should beat browsers written in other languages on at least a few measured parameters.

## Decisions

| Topic | Decision |
|---|---|
| Engine | Blood shell; system WebKitGTK 6.0 / GTK 4 renders pages |
| Native code | Tiny C shim allowed only for calls Blood cannot make; documented; all browser logic stays in Blood |
| Interface | Minimal, keyboard-first, one slim bar, command palette; mouse fully supported |
| New tab | Native: the Artery name and a search box. No web page is started for it |
| Search | Google from the address bar; URLs are detected and opened directly |
| Theme mood | Clinical and elegant: deep reds, near-blacks, bone whites, subtle loading pulse |
| Blocking | On by default, per-site toggle, YouTube exempt |
| Persistence | Logins, history, address suggestions, lazily restored tabs; private window |
| Extras | Downloads, find, zoom, media controls, tab sleeping, bookmarks |
| Cold start | Honest: no resident process, nothing preloaded while Artery is closed |
| Install | Per-user launcher entry, icon and `artery` command; default browser unchanged |
| Publishing | Local git only, in `~/Projects/artery`; nothing is pushed |
| Priority if cuts are needed | Reliable daily basics first, then speed, then extras and polish |

## Requirements

### Daily basics (protected)
- Tabs: open, close, reopen, switch, reorder *(reorder assumed)*.
- Address bar: search, URL entry, history suggestions, back, forward, reload, stop.
- Clear HTTPS state and certificate error page; never bypass certificate errors silently *(assumed)*.
- Google Search and google.com sign-in work, or the failure is documented.
- YouTube plays video with audio, including fullscreen. HTML audio and video work.
- Cookies persist. A private window stores nothing.
- A crashed web process shows a reload page and does not take down Artery *(assumed)*.

### Themes
- Arterial (default), Venous, Plasma (light), Clot (near-black).
- Switchable from the command palette without restart, and remembered.
- Readable contrast. The pulse stops when loading ends and respects the system's reduced-motion setting *(assumed)*.

### Extras
- Downloads to `~/Downloads` with progress, never overwriting an existing file.
- Find in page and zoom.
- Playing indicator, mute, picture-in-picture where WebKit supports it, fullscreen.
- Background tabs sleep after a delay, except those playing media. Returning reloads them.
- Bookmarks, searchable from the palette.

### Shortcuts *(assumed, conventional)*
Ctrl+T new tab, Ctrl+W close, Ctrl+Shift+T reopen, Ctrl+Tab next, Ctrl+L address, Ctrl+K palette, Ctrl+F find, Ctrl+D bookmark, Ctrl+M mute, Ctrl+Shift+N private window, Ctrl +/-/0 zoom, F11 fullscreen.

## Performance

Measure cold start, total memory across all processes, page load and binary size.

- Rivals: Chrome, Firefox, and Servo's servoshell if a prebuilt binary runs. Anything that will not run is listed as untested.
- Fresh profiles, same pages, repeated runs, medians and spread reported.
- Cold start means a true launch with nothing resident. State whether the disk cache was warm.
- Page load is reported with blocking on and off.
- Binary size is reported with a note that Artery uses the system's WebKit.
- Losses are reported too. JavaScript speed is WebKit's, not Artery's.

## Overnight rules

- The user installs the system packages before bed. No sudo is used afterwards.
- Test windows may open on the real desktop. Test audio goes to a silent output; the user's normal output is left as it was.
- Tests use separate profiles, never the user's own browser profiles or accounts.
- Close only programs started for this work.

## Commits

Small commits, one idea each, with plain messages that say what changed. The project should build at every commit.

## Out of scope

Extensions, sync, password manager, DRM services such as Netflix, Windows and macOS, a custom page engine.

## Risks

- Blood is pre-alpha: pin the compiler version and record it.
- Calling C from Blood may be limited: prove a window with a web view first, before building features.
- Google may show a captcha or refuse sign-in in embedded browsers: test and report, no evasion.
- YouTube needs system video codecs: check before the user sleeps.

## Done means

1. A clean build from the README's steps.
2. Every daily basic checked in the running app, with evidence; anything unverified is listed.
3. `BENCHMARKS.md` with method, raw results, wins and losses.
4. Launcher entry works.
5. Clean git history and a morning report.
