# Artery

A small, fast, keyboard-first web browser for Linux, written in [Blood](https://github.com/anomalyco/blood).

Artery itself is the window, tabs, address bar, themes, blocking, history and
downloads: about 1 MB in all, with no C and no JavaScript of its own. Pages are
drawn by WebKitGTK, the system's copy of the engine behind Safari. That is why YouTube and
modern sites work, and also why a page's own scripts run at WebKit's speed, not Artery's.

![Link labels on a Wikipedia page](share/media/labels.png)

[Watch the 24-second video](share/media/hype.mp4) (sound on). The browser footage is real, with page loading
waits cut out, and a small bot plays the game. The Wikipedia pages in it are CC BY-SA 4.0.

See [BENCHMARKS.md](BENCHMARKS.md) for how it compares with Chrome, Firefox and Servo,
including where it loses.

## Build and install

On Fedora, install the libraries, then [Blood](https://github.com/anomalyco/blood) 0.0.28 and Clang 16 or later:

```sh
sudo dnf install webkitgtk6.0-devel gtk4-devel clang lld
./build.sh
./install.sh            # for your user only; "./install.sh remove" undoes it
```

Installing adds a launcher entry and the `artery` command. It does not change your default browser.

```
artery [--incap] [--profile DIR] [ADDRESS...]
```

`--profile` keeps everything, downloads included, in one folder of your choice.

## Using it

Type in the address bar to search or go somewhere. **Ctrl+K** opens the palette, which lists
every command, theme, open tab and bookmark.

**Shortcuts for sites** start with a slash: `/yt cats` searches YouTube and `/w blood` Wikipedia. There are also
`/gh`, `/maps`, `/r`, `/so`, `/mdn`, `/hn`, `/imdb`, `/g` and `/ddg`; type `/` to see them.

**Quick answers** appear as you type: `18*24`, `15% of 80`, `5 km in miles`, `time in tokyo`. Enter copies
the answer. They are worked out on your computer; nothing is sent anywhere.

**Peek:** Shift+click a link to look at it over the current page. Escape closes it, and Enter keeps it as a tab.

**Press by name:** Ctrl+Space, then type what a button says. "done" highlights the button called Done, and Enter
presses it. If several match, the arrow keys move between them by position and Tab goes through them in order.
It finds links, tick boxes, text boxes and lists too, and icon buttons by the name they give screen readers. So a whole
form can be filled in without the mouse. Before you type, the form's own button is already highlighted, but never one
called something like Delete or Pay. If a button changes just before you press Enter, it is not pressed.

**Every shortcut** is on one card: Ctrl+/.

**Link labels:** Ctrl+J puts letters on everything you can click in the page. Type them to click it.
Ctrl+Shift+J opens the link in a background tab instead.

**Reader:** Ctrl+E shows just the article, in your theme. Zoom and "Reader: wider lines" in the palette are remembered.

**The runner:** press Space in the empty search box, or on a page that could not load. Space jumps, Down ducks.

| Keys | |
| --- | --- |
| Ctrl+Space | Press something by name; Escape leaves |
| ↳ Enter, Shift+Enter, Ctrl+Enter | Press, press and keep going, open a link in the background |
| Ctrl+/ | All shortcuts |
| Ctrl+J, Ctrl+Shift+J | Label links, to open here or in the background |
| Ctrl+E | Reader |
| Shift+click | Peek at a link |
| Ctrl+K | Command palette |
| Ctrl+L | Search or enter address |
| Ctrl+T, Ctrl+W, Ctrl+Shift+T | New, close, reopen tab |
| Ctrl+Tab, Ctrl+1 to Ctrl+9 | Switch tabs |
| Ctrl+Shift+PgUp, PgDn | Move tab |
| Alt+Left, Alt+Right | Back, forward |
| Ctrl+R, Ctrl+Shift+R | Reload, reload without cache |
| Ctrl+F | Find in page |
| Ctrl+D | Bookmark |
| Ctrl+M | Mute tab |
| Ctrl+Shift+B | Blocking on or off for this site |
| Ctrl++, Ctrl+-, Ctrl+0 | Zoom |
| F11 | Full screen |
| Ctrl+H, Ctrl+Shift+O, Ctrl+Shift+Y | History, bookmarks, downloads |
| Ctrl+Shift+Del | Clear browsing data |
| Ctrl+Shift+N | InCap (private) window |
| Ctrl+Q | Quit |

**Lists:** Ctrl+H opens your history by day, Ctrl+Shift+O your bookmarks and Ctrl+Shift+Y your downloads. Type to
search, Enter opens, and Del takes a line out. Pages opened before dates were kept appear under "Earlier".

**Clearing:** Ctrl+Shift+Del clears the last hour, today, or all history and cache. Cookies and logins are a separate
choice, and Artery always asks once more before clearing.

**InCap (In Capillary):** Ctrl+Shift+N opens a blue window that forgets its history, cookies, logins and site data
when it closes. Downloads and bookmarks stay. It hides your browsing from this computer, not from websites, your
employer or your internet provider.

**Permissions:** a site must ask before it uses your camera, microphone, screen, location, clipboard, mouse pointer or
notifications. Allow and Block are remembered for that site, "Not now" only until the page is opened again. Screens are
asked about every time. With the keyboard, the answers are at the top of Ctrl+K. "Site permissions" there
lists every answer and changes it.

**Themes:** Arterial (deep red), Venous (dark plum), Plasma (warm light) and Clot (near black).
Sites that support dark mode follow the theme.

**Blocking** covers about 120 common ad and tracking hosts when other sites load them. YouTube is left alone so
that playback stays reliable, which means its ads stay too.

**Tabs** restored from last time load when you first look at them. A tab unused for 20 minutes
is put to sleep to free its memory, unless it is playing something; it reloads when you return.

Settings live in `~/.local/share/artery/settings`, one per line, a tab between name and value:
`theme`, `search` (Google or DuckDuckGo), `sleep` (minutes, 0 for never), `allow` (a site
where blocking is off), `reader-width`, `reader-size`, `site` (what a site may use) and `shortcut`. A shortcut is a word, a space and an address, with `%s`
where the words go: `shortcut<tab>nix https://search.nixos.org/packages?query=%s`.

## Known limits

- **Google may ask for a captcha before showing results.** It does this to WebKitGTK browsers on some
  connections, with or without Artery's own settings. If it keeps happening, choose
  "Search with DuckDuckGo" in the palette.
- The reader works from the HTML a page arrives with, so it finds nothing on pages that build their text with scripts.
- Link labels do not reach inside embedded pages. Press by name reaches those that belong to the same site, but not
  ones from other sites, such as most sign-in and payment boxes and embedded players.
- Neither finds buttons that a site keeps in a "shadow root", as some newer sites do.
- Video calls need WebRTC, which Fedora's WebKitGTK is built without. The camera and microphone themselves work.
- No extensions, password manager, sync or picture-in-picture.
- Sites using DRM, such as Netflix, are not expected to play.
- On laptops with a second, sleeping graphics chip, WebKit wakes it when the first page opens,
  which can add over a second. Artery wakes it early while you type an address, but not when a page opens at launch. If your screen is driven by the Intel or AMD chip, this avoids it, but limits
  pages to about 60 frames a second:

  ```sh
  WEBKIT_FORCE_VBLANK_TIMER=1 artery
  ```

## How it is put together

| File | |
| --- | --- |
| `src/main.blood` | Options, start-up, the event loop |
| `src/browser.blood` | What the browser does: tabs, loading, commands |
| `src/window.blood` | The window and its widgets |
| `src/events.blood` | Callbacks from GTK and WebKit, turned into events |
| `src/lists.blood`, `asking.blood` | History and the other lists; questions from sites |
| `src/naming.blood` | Press by name, and the shortcut card |
| `src/graphics.blood` | Picks the graphics driver and wakes a sleeping chip |
| `src/page.blood` | The library WebKit loads beside each page, which finds links for Ctrl+J and names for Ctrl+Space |
| `src/reader.blood` | Finds the article in a page and rebuilds it safely |
| `src/runner.blood`, `track.blood` | The game: its rules, and drawing it |
| `src/native.blood` | The GTK, GLib and WebKit functions Artery calls |
| `src/address.blood`, `answers.blood`, `hints.blood`, `names.blood`, `command.blood`, `theme.blood`, `blocker.blood`, `pages.blood`, `store.blood`, `permissions.blood` | Plain logic, tested without a window |

Callbacks only post events. The main loop takes them one at a time and hands each to the browser,
so state changes in one place. The one exception is the game, whose keys and drawing act at once.

## Tests

```sh
blood test                     # logic
python3 tools/testbed.py serve &    # a private display, so nothing appears on yours
python3 tools/ui_test.py       # drives the real browser against a local web server
```

## Licence

[MIT](LICENSE)
