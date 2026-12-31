<div align="center">

<img src="share/artery.svg" width="96" alt="">

# Artery

**A tiny, fast, keyboard-first web browser for Linux, written in [Blood](https://github.com/anomalyco/blood).**

[Install](#install) · [What it does](#what-it-does) · [Shortcuts](#shortcuts) · [Benchmarks](BENCHMARKS.md) · [Known limits](#known-limits)

<a href="https://cdn.jsdelivr.net/gh/ShashGreninja/Artery@c7abb7d0d125258df98fca7927c794a16509ea24/share/media/artery.mp4"><img src="share/media/preview.webp" width="800" alt="Artery in 24 seconds: click to watch with sound"></a>

**[▶ Watch it with sound](https://cdn.jsdelivr.net/gh/ShashGreninja/Artery@c7abb7d0d125258df98fca7927c794a16509ea24/share/media/artery.mp4)** (24 seconds)

</div>

## Why Artery

| | Artery | Chrome | Firefox | Servo |
| --- | ---: | ---: | ---: | ---: |
| **Opens in** | 119 ms | 427 ms | 775 ms | **87 ms** |
| **Page to page** | **18 ms** | 24 ms | 34 ms | 52 ms |
| **Memory, empty window** | **43 MB** | 314 MB | 782 MB | 103 MB |
| **Memory, five tabs** | **346 MB** | 397 MB | 804 MB | – |
| **Size on disk** | **1.2 MB** | 462 MB | 351 MB | 131 MB |

Measured on one laptop. Artery does not win everything: the first page you open in a session is slower than in Chrome.
[BENCHMARKS.md](BENCHMARKS.md) has the method, the rest of the numbers and the losses.

Artery itself is the window, tabs, address bar, themes, blocking, history and downloads, with no C and no JavaScript of its own.
Pages are drawn by WebKitGTK, your system's copy of the engine behind Safari, so YouTube and modern sites work. That engine is
another 123 MB, shared with other apps.

## What it does

### Press anything by typing its name

<img src="share/media/names.png" width="800" alt="Typing done highlights the Done button on a form">

**Ctrl+Space**, type `done`, **Enter**. The button called Done is pressed. If several match, the arrow keys move between them.
It finds links, tick boxes, text boxes, lists and icon buttons too, so you can fill in a whole form without the mouse.
If a button changes just before you press Enter, it is left alone.

### And the rest

<table>
<tr>
<td width="50%"><img src="share/media/labels.png" alt="Letters on every link of a Wikipedia page"><br><b>Link labels</b> · Ctrl+J<br>Every link gets a letter or two. Type them to click it.</td>
<td width="50%"><img src="share/media/peek.png" alt="A page floating over another page"><br><b>Peek</b> · Shift+click<br>Look at a link over the current page. Escape closes it, Enter keeps it as a tab.</td>
</tr>
<tr>
<td><img src="share/media/reader.png" alt="An article in the reader"><br><b>Reader</b> · Ctrl+E<br>Just the article, in your theme. Written entirely in Blood.</td>
<td><img src="share/media/shortcut.png" alt="Typing /w artery offers a Wikipedia search"><br><b>Search any site</b> · <code>/yt</code> <code>/w</code> <code>/gh</code><br>And answers as you type: <code>18*24</code>, <code>5 km in miles</code>, <code>time in tokyo</code>. Worked out on your computer.</td>
</tr>
<tr>
<td><img src="share/media/runner.png" alt="A blood cell jumping over a clot"><br><b>The runner</b> · Space on the start page<br>A little blood cell for when you are offline. Space jumps, Down ducks.</td>
<td valign="top"><br><b>InCap (In Capillary)</b> · Ctrl+Shift+N<br>A private window that forgets history, cookies and logins when it closes.<br><br><b>Blocking</b><br>About 120 ad and tracking hosts are blocked from the start. YouTube is left alone so that it keeps working.<br><br><b>Permissions</b><br>Sites must ask before they use your camera, microphone, location and more.</td>
</tr>
</table>

### Five colours of blood

<img src="share/media/themes.png" width="800" alt="The start page in Arterial, Venous, Plasma, Clot and InCap">

Arterial, Venous, Plasma and Clot, plus blue for InCap windows. Pick one with Ctrl+K; sites that support dark mode follow it.

## Install

On Fedora, install the libraries and [Blood](https://github.com/anomalyco/blood), then build Artery:

```sh
sudo dnf install git webkitgtk6.0-devel gtk4-devel clang lld
curl -fsSL https://blood-lang.org/install.sh | sh
export PATH="$HOME/.blood/bin:$PATH"
git clone https://github.com/ShashGreninja/Artery && cd Artery
./build.sh
./install.sh            # for your user only; "./install.sh remove" undoes it
```

Installing adds a launcher entry and the `artery` command. It does not change your default browser.

```
artery [--incap] [--profile DIR] [ADDRESS...]
```

`--profile` keeps everything, downloads included, in one folder of your choice.

Other Linux distributions should work with GTK 4.12 and WebKitGTK 2.40 (the 6.0 API) or newer, but only Fedora 45 has been tested. Their packages have other names.
There is no macOS version.

### Trying it on Windows, with WSL

Artery is a Linux program, but Windows can run Linux programs in their own windows through WSL 2, on Windows 11 and up-to-date Windows 10.
**This has not been tested on Windows yet.** The Linux steps were checked on a clean copy of Fedora 45. If you try it, please
[say how it went](https://github.com/ShashGreninja/Artery/issues).

1. In PowerShell, bring WSL up to date and see which versions of Fedora it offers:

   ```powershell
   wsl --update
   wsl --list --online
   ```

2. Install the newest one, with the number from that list in place of `NN`, and open it. It asks you to choose a user name.

   ```powershell
   wsl --install FedoraLinux-NN
   wsl -d FedoraLinux-NN
   ```

3. In Fedora, get the tools and Blood:

   ```sh
   sudo dnf install git webkitgtk6.0-devel gtk4-devel clang lld
   curl -fsSL https://blood-lang.org/install.sh | sh
   export PATH="$HOME/.blood/bin:$PATH"
   ```

4. Build Artery and start it:

   ```sh
   cd ~
   git clone https://github.com/ShashGreninja/Artery && cd Artery
   ./build.sh && ./install.sh
   artery
   ```

Keep the folder inside Linux, as above, rather than under `/mnt/c`, where building is much slower.

**If the window opens but pages stay blank**, WebKit may not be getting on with the graphics driver. Try:

```sh
WEBKIT_DISABLE_DMABUF_RENDERER=1 artery
```

Expect it to be slower than on Linux itself: the numbers above do not apply to WSL.

## Shortcuts

**Ctrl+K** lists every command, theme, open tab and bookmark. **Ctrl+/** shows this list inside Artery.

<details>
<summary><b>All shortcuts</b></summary>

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

</details>

## More detail

<details>
<summary><b>Pressing by name</b></summary>

- Before you type, the form's own button is already highlighted, but never one called something like Delete or Pay.
- Tab goes through the matches in order. A match further down the page is scrolled to.
- Icon buttons are found by the name they give screen readers.

</details>

<details>
<summary><b>Site shortcuts and settings</b></summary>

Type `/` to see the shortcuts: `/yt`, `/w`, `/gh`, `/maps`, `/r`, `/so`, `/mdn`, `/hn`, `/imdb`, `/g` and `/ddg`.

Settings live in `~/.local/share/artery/settings`, one per line, a tab between name and value:
`theme`, `search` (Google or DuckDuckGo), `sleep` (minutes, 0 for never), `allow` (a site
where blocking is off), `reader-width`, `reader-size`, `site` (what a site may use) and `shortcut`. A shortcut is a word, a space and an address, with `%s`
where the words go: `shortcut<tab>nix https://search.nixos.org/packages?query=%s`.

</details>

<details>
<summary><b>History, privacy and permissions</b></summary>

- **Lists:** Ctrl+H opens your history by day, Ctrl+Shift+O your bookmarks and Ctrl+Shift+Y your downloads. Type to search, Enter opens, and Del
  takes a line out. Pages opened before dates were kept appear under "Earlier".
- **Clearing:** Ctrl+Shift+Del clears the last hour, today, or all history and cache. Cookies and logins are a separate choice, and Artery always
  asks once more first.
- **InCap** keeps downloads and bookmarks. It hides your browsing from this computer, not from websites, your employer or your internet provider.
- **Permissions:** Allow and Block are remembered for that site, "Not now" only until the page is opened again. Screens are asked about every time.
  With the keyboard, the answers are at the top of Ctrl+K. "Site permissions" there lists every answer and changes it.
- **Blocking** covers hosts that other sites load. Because YouTube is left alone, its ads stay too.

</details>

<details>
<summary><b>Tabs</b></summary>

Tabs restored from last time load when you first look at them. A tab unused for 20 minutes is put to sleep to free its memory, unless it is playing
something; it reloads when you return.

</details>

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

<details>
<summary><b>How it is put together</b></summary>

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

</details>

## Tests

```sh
blood test                     # logic
python3 tools/testbed.py serve &    # a private display, so nothing appears on yours
python3 tools/ui_test.py       # drives the real browser against a local web server
```

## Credits

The footage of Artery in the video is real, with page loading waits cut out. The donor form was made for it, and a small bot plays the game.
The Wikipedia pages in the video and pictures are "Artery" and "Heart", CC BY-SA 4.0.

[MIT](LICENSE)
