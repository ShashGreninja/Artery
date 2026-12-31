#!/usr/bin/env python3
"""End-to-end tests: drives a real Artery window on the private display.

A local web server serves the pages and notes what the browser asks for, so each check
rests on what Artery did rather than on how it looked.

  tools/testbed.py serve &      start the display first
  tools/ui_test.py [NAME...]    run all tests, or those whose name contains NAME
"""
import http.server, json, os, shutil, signal, subprocess, sys, tempfile, threading, time, urllib.parse

HERE = os.path.dirname(os.path.abspath(__file__))
ARTERY = os.path.join(HERE, "..", "build", "artery")
sys.path.insert(0, HERE)
import testbed

started = []       # pids, so a failed test can clean up after itself
seen = []          # (path, headers) of every request
CLIP = os.path.join(tempfile.gettempdir(), f"artery-clip-{os.getuid()}.mp4")


class Pages(http.server.BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"
    def log_message(self, *a): pass
    def do_GET(self):
        seen.append((self.path, dict(self.headers)))
        path = urllib.parse.urlparse(self.path).path
        head, code, kind = {}, 200, "text/html; charset=utf-8"
        body = PAGES.get(path, "<title>ok</title>ok")
        if path == "/clip.mp4":
            data = open(CLIP, "rb").read(); kind = "video/mp4"
            rng = self.headers.get("Range")
            head["Accept-Ranges"] = "bytes"
            if rng:
                a, b = rng[6:].split("-"); a = int(a); b = int(b) if b else len(data) - 1
                head["Content-Range"] = f"bytes {a}-{b}/{len(data)}"; data = data[a:b + 1]; code = 206
        else: data = body.encode()
        if path == "/file": kind = "application/octet-stream"; head["Content-Disposition"] = 'attachment; filename="../re port.bin"'
        if path == "/cookie": head["Set-Cookie"] = "kept=yes; Max-Age=86400"
        try:
            self.send_response(code); self.send_header("Content-Type", kind); self.send_header("Content-Length", str(len(data)))
            self.send_header("Cache-Control", "no-store")
            for k, v in head.items(): self.send_header(k, v)
            self.end_headers(); self.wfile.write(data)
        except (BrokenPipeError, ConnectionResetError): pass


SAY = "<script>const say=x=>fetch('/say?'+encodeURIComponent(x));</script>"
PAGES = {
    "/one": f"<title>Page one</title>{SAY}<body style='margin:0'><a href='/two' style='display:block;height:300px;font-size:60px'>two</a><script>addEventListener('pageshow',()=>say('one shown'))</script>",
    "/article": f"<title>Site</title>{SAY}<nav>menu</nav><h1>Story</h1><div class=story><p>{'Blood carries oxygen around the body. ' * 30}</p><img src=/shown.png><p><a href=/two style='display:block'>{'next page ' * 60}</a></p></div><script>say('article ran')</script><script>document.write('<p>'+'late '.repeat(200))</script>",
    "/two": f"<title>Page two</title>{SAY}<script>addEventListener('pageshow',()=>say('two shown'))</script>",
    "/opener": f"<title>Opener</title>{SAY}<body style='margin:0'><button style='width:100%;height:300px' onclick=\"window.open('/popup')\">open</button><script>onmessage=e=>say('from popup: '+e.data)</script>",
    "/popup": "<title>Popup</title><script>opener.postMessage('hello','*');setTimeout(close,300)</script>",
    "/forms": f"<title>Form</title>{SAY}<body style='margin:0'><form action=/sent><input name=q style='width:100%;height:120px'></form><a href=/two target=_blank style='display:block;height:200px'>new window</a><script>say('form shown')</script>",
    "/toform": f"<title>To form</title>{SAY}<body style='margin:0'><a href='/forms' style='display:block;height:700px'>form</a><script>say('toform shown')</script>",
    "/dl": "<title>Download</title><body style='margin:0'><a href='/file' style='display:block;height:300px'>get</a>",
    "/file": "0123456789",
    "/video": f"<title>Video</title>{SAY}<body style='margin:0'><video id=v src='/clip.mp4' loop style='width:640px;height:360px' onclick='v.play()'></video><script>setInterval(()=>{{const q=v.getVideoPlaybackQuality();say(JSON.stringify({{t:v.currentTime,frames:q.totalVideoFrames,muted:v.muted}}))}},700)</script>",
    "/trackers": f"<title>Trackers</title>{SAY}<script>const go=(n,u)=>fetch(u,{{mode:'no-cors',cache:'no-store'}}).then(()=>say(n+' loaded'),()=>say(n+' blocked'));go('tracker','https://www.google-analytics.com/analytics.js');go('plain','https://www.wikipedia.org/robots.txt')</script>",
    "/theme": f"<title>Theme</title>{SAY}<script>const q=matchMedia('(prefers-color-scheme: dark)');say('dark '+q.matches);q.onchange=()=>say('dark '+q.matches)</script>",
    "/size": f"<title>Size</title>{SAY}<body style='margin:0'><div id=d style='height:300px;background:#888'>full</div><script>let l='';setInterval(()=>{{const n='size '+innerWidth+'x'+innerHeight+(document.fullscreenElement?' element':'');if(n!=l)say(l=n)}},100);d.onclick=()=>document.fullscreenElement?document.exitFullscreen():d.requestFullscreen()</script>",
    "/plain": "<title>Plain</title><h1>Plain old page</h1>",
    "/camera": f"<title>Camera</title>{SAY}<body style='margin:0'><button id=b style='width:100%;height:600px'>call</button><script>b.onclick=()=>navigator.mediaDevices.getUserMedia({{video:true,audio:true}}).then(s=>say('got '+s.getTracks().length),e=>say('refused '+e.name));navigator.permissions.query({{name:'camera'}}).then(p=>say('state '+p.state))</script>",
    "/where": f"<title>Where</title>{SAY}<body style='margin:0'><button id=b style='width:100%;height:600px'>find</button><script>b.onclick=()=>navigator.geolocation.getCurrentPosition(()=>say('found'),e=>say('refused '+e.code))</script>",
    "/keeps": f"<title>Keeps capillarymark</title>{SAY}<script>localStorage.x='capillarymark';document.cookie='c=capillarymark;max-age=9999';caches.open('capillarymark');indexedDB.open('capillarymark');say('kept '+localStorage.x)</script>",
    "/form": f"""<title>Form</title>{SAY}<style>body{{margin:20px;font-size:20px}}button,select,input,a{{font-size:20px;margin:6px}}</style>
        <button aria-label='More options' onclick="say('pressed more')">⋮</button> <button onclick="say('pressed menu')">Menu</button>
        <form onsubmit="say('sent '+who.value+' '+land.value+' '+ok.checked);return false"><button type=button onclick="say('pressed delete')">Delete account</button>
        <label>Email <input id=who autofocus></label> <label>Country <select id=land><option>Chad<option>Peru<option>Togo</select></label>
        <label><input type=checkbox id=ok onchange="say('ticked '+ok.checked)"> I agree</label> <button>Done</button></form>
        <p><button onclick="say('row 1')">Pick</button> <button onclick="say('row 2')">Pick</button><p><button onclick="say('row 3')">Pick</button> <button onclick="say('row 4')">Pick</button>
        <p><button disabled onclick="say('pressed off')">Offline</button> <button id=swap onclick="say('pressed '+swap.textContent)">Archive</button>
        <a href=/two>Next page</a> <span style='position:relative'><button onclick="say('pressed covered')">Hidden thing</button><i style='position:absolute;inset:-9px;background:#ccc'></i></span>
        <div id=shadow></div><iframe srcdoc="<button onclick='parent.fetch(`/say?pressed inside`)'>Accept cookies</button>" style='height:60px'></iframe>
        <div style='height:2500px'></div><button onclick="say('pressed far')">Far away</button><div style='height:600px'></div>
        <script>onkeydown=e=>say('key '+e.key);addEventListener('pageshow',()=>say('form ready'))</script>""",
    "/keys": f"<title>Keys</title>{SAY}<body><input id=i autofocus><script>i.oninput=()=>say('typed '+i.value);onkeydown=e=>{{if(e.key=='Escape')say('escape')}}</script>",
}


class Artery:
    def __init__(self, *args, profile=None, settings=None, env={}):
        self.env = env
        self.profile = profile or tempfile.mkdtemp(prefix="artery-test-")
        if settings:
            os.makedirs(self.profile + "/data", exist_ok=True); open(self.profile + "/data/settings", "w").write(settings)
        self.start(*args)
    def start(self, *args):
        env = {"PULSE_SINK": "artery_silent", "GTK_A11Y": "none", **self.env}
        self.pid = testbed.ask(["run", [ARTERY, "--profile", self.profile, *args], env, os.getcwd()])
        started.append(self.pid); time.sleep(1.2)
    def key(self, *keys):
        for k in keys: testbed.ask(["key", k]); time.sleep(0.15)
    def type(self, text): testbed.ask(["type", text]); time.sleep(0.1)
    def click(self, x, y, *b): testbed.ask(["click", x, y, *b]); time.sleep(0.15)
    def open(self, path): self.key("ctrl+l"); self.type(f"{BASE}{path}"); self.key("enter")
    def saved(self, name):
        try: return open(f"{self.profile}/data/{name}").read()
        except FileNotFoundError: return ""
    def alive(self):
        try: return open(f"/proc/{self.pid}/stat").read().rsplit(")", 1)[1].split()[0] != "Z"
        except FileNotFoundError: return False
    def quit(self):
        if self.alive(): self.key("ctrl+q")
        wait(lambda: not self.alive(), "Artery to quit")
    def children(self, name):
        out = subprocess.run(["pgrep", "-f", name], capture_output=True, text=True).stdout.split()
        return [int(p) for p in out if ancestor(int(p), self.pid)]


def ancestor(pid, want):
    while pid > 1:
        if pid == want: return True
        try: pid = int(open(f"/proc/{pid}/stat").read().rsplit(")", 1)[1].split()[1])
        except (FileNotFoundError, IndexError): return False
    return False


def painted(): time.sleep(0.4)   # pages report in just before they are drawn

def wait(check, what, seconds=8):
    end = time.time() + seconds
    while time.time() < end:
        r = check()
        if r: return r
        time.sleep(0.05)
    raise AssertionError("timed out waiting for " + what)

def paths(): return [p for p, _ in seen]
def said(text): return any(p.startswith("/say?") and text in urllib.parse.unquote(p) for p in paths())
def says(): return [urllib.parse.unquote(p[5:]) for p in paths() if p.startswith("/say?")]


def test_addresses_and_history():
    a = Artery(); a.type(f"{BASE}/one"); a.key("enter")
    wait(lambda: said("one shown"), "page one"); painted()
    a.click(300, 200); wait(lambda: said("two shown"), "the link to open page two")
    seen.clear(); a.key("alt+left"); wait(lambda: said("one shown"), "Back")
    seen.clear(); a.key("alt+right"); wait(lambda: said("two shown"), "Forward")
    seen.clear(); a.key("ctrl+r"); wait(lambda: said("two shown"), "Reload")
    wait(lambda: "Page one" in a.saved("history") and "Page two" in a.saved("history"), "history")
    a.quit()

def test_tabs_close_reopen_and_restore():
    a = Artery(BASE + "/one"); wait(lambda: said("one shown"), "page one")
    a.key("ctrl+t"); a.type(f"{BASE}/two"); a.key("enter"); wait(lambda: said("two shown"), "page two")
    seen.clear(); a.key("ctrl+w", "ctrl+shift+t"); wait(lambda: said("two shown"), "the closed tab to come back")
    a.quit()
    tabs = a.saved("tabs"); assert "Page one" in tabs and "Page two" in tabs and tabs.startswith("front\t1"), tabs
    seen.clear(); a.start(); wait(lambda: said("two shown"), "the front tab to be restored")
    assert "/one" not in paths(), "background tabs must stay asleep"
    a.key("ctrl+1"); wait(lambda: said("one shown"), "a sleeping tab to wake"); a.quit()

def test_ctrl_click_opens_behind():
    a = Artery(BASE + "/one"); wait(lambda: said("one shown"), "page one"); painted()
    testbed.ask(["hold", "ctrl", 1]); a.click(300, 200); testbed.ask(["hold", "ctrl", 0])
    wait(lambda: said("two shown"), "the link to open"); a.quit()
    assert a.saved("tabs").startswith("front\t0") and "Page two" in a.saved("tabs"), a.saved("tabs")

def test_popups_can_talk_and_close():
    a = Artery(BASE + "/opener"); wait(lambda: "/opener" in paths(), "the page"); time.sleep(0.6)
    a.click(300, 200); wait(lambda: said("from popup: hello"), "the popup's message")
    time.sleep(1); a.quit(); assert "Popup" not in a.saved("tabs"), "the popup should have closed its tab"

def test_downloads_are_safe_and_never_overwrite():
    a = Artery(BASE + "/dl"); wait(lambda: "/dl" in paths(), "the page"); time.sleep(0.6)
    d = a.profile + "/downloads"
    a.click(300, 200); wait(lambda: os.path.isdir(d) and len(os.listdir(d)) == 1, "the download")
    a.click(300, 200); wait(lambda: len(os.listdir(d)) == 2, "the second download"); time.sleep(0.5); a.quit()
    names = sorted(os.listdir(d)); print("     saved as", names)
    assert all(open(f"{d}/{n}").read() == "0123456789" for n in names)

def test_cookies_last_but_not_in_private_windows():
    a = Artery(BASE + "/cookie"); wait(lambda: "/cookie" in paths(), "the page"); time.sleep(0.8); a.quit()
    seen.clear(); a.start(BASE + "/two"); wait(lambda: said("two shown"), "page two")
    assert any("kept=yes" in h.get("Cookie", "") for _, h in seen), "the cookie was lost"
    a.quit()
    before = {n: a.saved(n) for n in ("history", "tabs", "settings", "bookmarks")}
    seen.clear(); a.start("--incap", BASE + "/one"); wait(lambda: said("one shown"), "the private page")
    assert not any("kept=yes" in h.get("Cookie", "") for _, h in seen), "a private window saw a saved cookie"
    a.quit(); assert before == {n: a.saved(n) for n in before}, "a private window saved something"

def test_video_and_sound_play():
    if not os.path.exists(CLIP):
        subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-f", "lavfi", "-i", "testsrc=size=640x360:rate=30:duration=6", "-f", "lavfi", "-i",
                        "sine=frequency=440:duration=6", "-c:v", "libx264" if "libx264" in subprocess.run(["ffmpeg", "-hide_banner", "-encoders"], capture_output=True, text=True).stdout else "libopenh264",
                        "-pix_fmt", "yuv420p", "-c:a", "aac", "-shortest", CLIP], check=True)
    a = Artery(BASE + "/video"); wait(lambda: said("frames"), "the player"); a.click(300, 200)
    def stats():
        return [json.loads(s) for s in says() if s.startswith("{")]
    wait(lambda: stats()[-1]["t"] > 1.5 and stats()[-1]["frames"] > 20, "frames to be shown")
    print("    ", stats()[-1])
    def streams(): return subprocess.run(["pactl", "list", "sink-inputs"], capture_output=True, text=True).stdout
    assert "Corked: no" in streams(), "no sound is flowing"
    a.quit()

def test_mute_silences_the_tab():
    a = Artery(BASE + "/video"); wait(lambda: said("frames"), "the player"); a.click(300, 200)
    wait(lambda: loudness() > 500, "sound"); a.key("ctrl+m"); time.sleep(0.5)
    quiet = loudness(); a.key("ctrl+m"); wait(lambda: loudness() > 500, "sound to return"); a.quit()
    assert quiet < 5, f"still sounding while muted: {quiet}"

def loudness():
    """The loudest sample in half a second of what the silent output receives."""
    import array
    p = subprocess.Popen(["parec", "-d", "artery_silent.monitor", "--format=s16le", "--channels=1"], stdout=subprocess.PIPE)
    data = p.stdout.read(44100); p.terminate(); p.wait()
    return max(map(abs, array.array("h", data)))

def test_zoom_and_full_screen():
    a = Artery(BASE + "/size"); wait(lambda: said("size 1280x"), "the page"); painted()
    first = [x for x in says() if x.startswith("size")][-1]
    a.key("ctrl+plus"); wait(lambda: says()[-1].split("x")[0] != first.split("x")[0], "zoom"); a.key("ctrl+0")
    wait(lambda: says()[-1] == first, "zoom to reset")
    a.key("f11"); wait(lambda: says()[-1] == "size 1280x800", "F11 to give the page the whole screen")
    a.key("f11"); wait(lambda: says()[-1] == first, "F11 to end")
    a.click(300, 200); wait(lambda: says()[-1] == "size 1280x800 element", "a page's own full screen")
    a.key("esc"); wait(lambda: says()[-1] == first, "Escape to end it"); a.quit()

def test_moving_and_switching_tabs():
    a = Artery(BASE + "/one"); wait(lambda: said("one shown"), "page one")
    a.key("ctrl+t"); a.type(f"{BASE}/two"); a.key("enter"); wait(lambda: said("two shown"), "page two")
    a.key("ctrl+shift+pageup"); a.key("ctrl+tab"); time.sleep(0.4); a.quit()
    t = a.saved("tabs"); assert t.index("Page two") < t.index("Page one") and t.startswith("front\t1"), t

def test_a_second_launch_uses_the_open_window():
    home = tempfile.mkdtemp(prefix="artery-test-")
    env = {"PULSE_SINK": "artery_silent", "GTK_A11Y": "none", "XDG_DATA_HOME": home + "/data", "XDG_CACHE_HOME": home + "/cache"}
    first = testbed.ask(["run", [ARTERY, BASE + "/one"], env, os.getcwd()]); started.append(first); wait(lambda: said("one shown"), "page one")
    second = testbed.ask(["run", [ARTERY, BASE + "/two"], env, os.getcwd()]); started.append(second); wait(lambda: said("two shown"), "the address to be handed over")
    gone = lambda p: not os.path.exists(f"/proc/{p}") or open(f"/proc/{p}/stat").read().rsplit(")", 1)[1].split()[0] == "Z"
    wait(lambda: gone(second), "the second launch to end"); assert not gone(first)
    testbed.ask(["key", "ctrl+q"]); wait(lambda: gone(first), "Artery to quit")
    t = open(home + "/data/artery/tabs").read(); assert "Page one" in t and "Page two" in t, t

def test_blocking_and_its_switch():
    a = Artery(BASE + "/trackers"); wait(lambda: said("plain loaded"), "an ordinary request"); wait(lambda: said("tracker "), "the tracker request")
    assert said("tracker blocked"), says()
    seen.clear(); a.key("ctrl+shift+b"); wait(lambda: said("tracker loaded"), "the tracker after switching blocking off", 12)
    assert "allow\t127.0.0.1" in a.saved("settings")
    seen.clear(); a.key("ctrl+shift+b"); wait(lambda: said("tracker blocked"), "blocking to return", 12); a.quit()

def test_themes_reach_pages_and_are_kept():
    a = Artery(BASE + "/theme"); wait(lambda: said("dark true"), "the dark theme")
    a.key("ctrl+k"); a.type("plasma"); a.key("enter"); wait(lambda: said("dark false"), "the light theme"); a.quit()
    assert "theme\tPlasma" in a.saved("settings")

def test_pages_keep_their_keys():
    a = Artery(BASE + "/keys"); wait(lambda: "/keys" in paths(), "the page"); time.sleep(0.5)
    a.type("tkw"); wait(lambda: said("typed tkw"), "typing"); a.key("esc"); wait(lambda: said("escape"), "Escape to reach the page")
    seen.clear(); a.key("ctrl+k", "esc"); time.sleep(0.4); assert not said("escape"), "Escape closed the palette and also reached the page"
    a.quit()

def test_a_crashed_page_does_not_take_artery_down():
    a = Artery(BASE + "/one"); wait(lambda: said("one shown"), "page one")
    for p in a.children("WebKitWebProcess"): os.kill(p, signal.SIGKILL)
    time.sleep(1); assert a.alive(), "Artery died with the page"
    seen.clear(); a.key("ctrl+r"); wait(lambda: said("one shown"), "the page to reload"); a.quit()

def test_unreachable_site_shows_a_page():
    a = Artery("http://127.0.0.1:9/"); time.sleep(1); assert a.alive()
    a.open("/two"); wait(lambda: said("two shown"), "browsing to go on"); a.quit()
    assert "127.0.0.1:9" not in a.saved("history"), "an error page was put in history"

def test_slash_shortcuts():
    a = Artery(settings=f"shortcut\tt {BASE}/find?q=\n"); a.type("/t red cells"); a.key("enter"); wait(lambda: "/find?q=red+cells" in paths(), "the shortcut's search")
    a.key("ctrl+l"); a.type("/t"); a.key("enter"); a.type("plasma"); a.key("enter")
    wait(lambda: "/find?q=plasma" in paths(), "a shortcut finished from the list"); a.quit()

def test_answers_are_copied():
    a = Artery(BASE + "/keys"); wait(lambda: "/keys" in paths(), "the page"); painted()
    a.key("ctrl+l"); a.type("18*24"); a.key("enter"); time.sleep(0.3); a.key("ctrl+v"); wait(lambda: said("typed 432"), "the answer to be pasted")
    a.key("ctrl+t"); a.type("(2+3)*4"); a.key("enter"); a.key("ctrl+1"); time.sleep(0.3); a.key("ctrl+a", "ctrl+v"); wait(lambda: said("typed 20"), "an answer from the start page")
    a.quit(); assert not any("find" in p for p in paths())

def shift_click(a, x, y):
    testbed.ask(["hold", "shift", 1]); a.click(x, y); testbed.ask(["hold", "shift", 0])

def test_peek_opens_over_the_page_and_goes_away():
    a = Artery(BASE + "/toform"); wait(lambda: said("toform shown"), "the page"); painted()
    n = len(a.children("WebKitWebProcess")); shift_click(a, 300, 400); wait(lambda: said("form shown"), "the peek"); painted()
    assert len(a.children("WebKitWebProcess")) > n
    a.key("esc"); wait(lambda: len(a.children("WebKitWebProcess")) == n, "its process to end")
    a.quit(); assert "/forms" not in a.saved("tabs") and "Form" not in a.saved("history"), a.saved("tabs")

def test_peek_becomes_a_tab_without_reloading():
    a = Artery(BASE + "/toform"); wait(lambda: said("toform shown"), "the page"); painted()
    shift_click(a, 300, 400); wait(lambda: said("form shown"), "the peek"); painted(); seen.clear()
    a.key("enter"); time.sleep(0.6); a.quit(); assert "/forms" not in paths(), "the page was loaded again"
    assert a.saved("tabs").startswith("front\t1") and "/forms" in a.saved("tabs"), a.saved("tabs")

def test_peek_leaves_enter_to_forms_and_keeps_links_inside():
    a = Artery(BASE + "/toform"); wait(lambda: said("toform shown"), "the page"); painted()
    shift_click(a, 300, 400); wait(lambda: said("form shown"), "the peek"); painted()
    a.click(400, 170); a.type("hi"); a.key("enter"); wait(lambda: "/sent?q=hi" in paths(), "the form to be sent")
    a.key("alt+left"); painted(); a.click(400, 300); wait(lambda: said("two shown"), "a new-window link to open in the peek")
    a.click(20, 400); time.sleep(0.4); a.quit(); assert "/two" not in a.saved("tabs"), a.saved("tabs")

def test_reader_shows_the_article_without_scripts_and_leaves_again():
    a = Artery(BASE + "/article"); wait(lambda: said("article ran"), "the page"); painted(); seen.clear()
    a.key("ctrl+e"); wait(lambda: "/shown.png" in paths(), "the reader's own copy of the picture"); painted()
    assert not said("article ran"), "a script ran in the reader"
    a.key("ctrl+k"); a.type("plasma"); a.key("enter"); painted(); a.key("ctrl+plus"); assert "/article" not in paths()
    a.key("ctrl+e"); wait(lambda: said("article ran"), "the page to come back"); a.quit()
    assert "reader-size\t110" in a.saved("settings") and a.saved("history").count("/article") == 1, a.saved("settings")

def test_reader_leaves_other_pages_alone():
    a = Artery(BASE + "/two"); wait(lambda: said("two shown"), "the page"); painted(); seen.clear()
    a.key("ctrl+e"); painted(); assert not paths(), paths(); a.quit()

def test_labels_open_links_and_reach_text_boxes():
    a = Artery(BASE + "/forms"); wait(lambda: said("form shown"), "the page"); painted()
    a.key("ctrl+j"); painted(); a.type("f"); time.sleep(0.3); a.type("hi"); a.key("enter"); wait(lambda: "/sent?q=hi" in paths(), "the text box to be reached")
    a.key("alt+left"); painted(); seen.clear(); a.key("ctrl+j"); painted(); a.key("esc"); time.sleep(0.2); a.key("ctrl+shift+j"); painted(); a.type("j"); wait(lambda: said("two shown"), "the link to open behind")
    a.quit(); assert a.saved("tabs").startswith("front\t0") and "/two" in a.saved("tabs"), a.saved("tabs")

def test_labels_follow_plain_links():
    a = Artery(BASE + "/toform"); wait(lambda: said("toform shown"), "the page"); painted()
    a.key("ctrl+plus", "ctrl+j"); painted(); a.type("f"); wait(lambda: said("form shown"), "the link to be followed"); a.quit()

def test_runner_starts_with_space_and_keeps_the_best():
    a = Artery(); a.key("space"); wait(lambda: a.saved("best-run").strip().isdigit(), "a run to end", 12)
    a.key("esc"); a.type(f"{BASE}/keys"); a.key("enter"); wait(lambda: "/keys" in paths(), "the search box to work again"); painted()
    a.type("a b"); wait(lambda: said("typed a b"), "Space to reach the page"); a.quit()
    a = Artery("--private"); a.key("space"); time.sleep(5); a.quit(); assert not a.saved("best-run"), "a private run was saved"

def test_runner_on_a_page_that_cannot_load():
    a = Artery("http://127.0.0.1:9/"); time.sleep(1); a.key("space"); wait(lambda: a.saved("best-run"), "a run to end", 12)
    a.key("esc"); a.open("/keys"); wait(lambda: "/keys" in paths(), "browsing to go on"); painted()
    a.type("x y"); wait(lambda: said("typed x y"), "Space to belong to the page again"); a.quit()

def test_unused_tabs_sleep_but_playing_ones_do_not():
    a = Artery(BASE + "/one", settings="sleep\t1\n"); wait(lambda: said("one shown"), "page one")
    a.key("ctrl+t"); a.type(f"{BASE}/video"); a.key("enter"); wait(lambda: said("frames"), "the player"); a.click(300, 200)
    wait(lambda: says()[-1].startswith("{") and json.loads(says()[-1])["t"] > 0.5, "the video to play")
    a.key("ctrl+t"); a.type(f"{BASE}/two"); a.key("enter"); wait(lambda: said("two shown"), "page two"); left = time.time()
    n = len(a.children("WebKitWebProcess")); wait(lambda: len(a.children("WebKitWebProcess")) < n, "the unused tab to sleep", 100)
    time.sleep(max(0, left + 92 - time.time())); seen.clear()
    wait(lambda: any(x.startswith("{") for x in says()), "the playing tab to still be awake")
    seen.clear(); a.key("ctrl+1"); wait(lambda: said("one shown"), "the unused tab to wake"); a.quit()


FAKE = {"ARTERY_FAKE_CAMERA": "1"}   # never a real camera

def test_a_site_must_ask_for_the_camera():
    page = BASE.replace("127.0.0.1", "localhost") + "/camera"
    a = Artery(page, env=FAKE); wait(lambda: said("state prompt"), "the page"); painted()
    a.click(600, 400); time.sleep(0.8); assert not said("got") and not said("refused"), "it did not wait for an answer"
    a.key("esc"); wait(lambda: said("refused NotAllowedError"), "Esc to refuse")
    assert "camera" not in a.saved("settings"), "Not now was remembered"
    seen.clear(); a.click(600, 400); wait(lambda: said("refused"), "a dismissed question to stay away")
    a.key("ctrl+r"); wait(lambda: said("state prompt"), "the reload"); painted(); seen.clear()
    a.click(600, 400); time.sleep(0.6); a.key("ctrl+k", "enter"); wait(lambda: said("got 2"), "the camera and microphone")
    a.quit(); seen.clear(); a.start(page); wait(lambda: said("state granted"), "the answer to be kept"); painted()
    a.click(600, 400); wait(lambda: said("got 2"), "no second question"); a.quit()
    seen.clear(); a.start("--incap", page); wait(lambda: said("state prompt"), "InCap to ask afresh"); a.quit()

def test_blocking_a_site_and_changing_your_mind():
    page = BASE.replace("127.0.0.1", "localhost") + "/where"
    a = Artery(page); wait(lambda: "/where" in paths(), "the page"); time.sleep(0.8)
    a.click(600, 400); time.sleep(0.8); a.key("ctrl+k", "down", "enter"); wait(lambda: said("refused 1"), "Block")
    assert "location no" in a.saved("settings"), a.saved("settings")
    seen.clear(); a.click(600, 400); wait(lambda: said("refused 1"), "the site to stay blocked")
    a.key("ctrl+k"); a.type("site perm"); a.key("enter"); time.sleep(0.2); a.key("delete"); time.sleep(0.2)
    assert "location" not in a.saved("settings"), "the answer was not forgotten"; a.quit()

def test_a_question_leaves_with_its_page():
    a = Artery(BASE.replace("127.0.0.1", "localhost") + "/camera", env=FAKE); wait(lambda: said("state prompt"), "the page"); painted()
    a.click(600, 400); time.sleep(0.8); a.open("/two"); wait(lambda: said("two shown"), "page two"); time.sleep(0.3)
    a.click(150, 155); a.key("ctrl+k"); a.type("allow"); a.key("esc"); a.quit()
    assert "camera" not in a.saved("settings"), "an old question was answered on a new page"

def test_history_lists_forgets_and_clears():
    a = Artery(BASE + "/one"); wait(lambda: said("one shown"), "page one"); a.open("/two"); wait(lambda: said("two shown"), "page two"); time.sleep(0.4)
    a.key("ctrl+h"); a.type("page one"); a.key("delete"); time.sleep(0.2)
    h = a.saved("history"); assert "Page one" not in h and "Page two" in h, h
    a.key("esc"); a.open("/one"); time.sleep(0.8); seen.clear(); a.key("ctrl+h"); a.type("page two"); a.key("enter"); wait(lambda: said("two shown"), "a page from history"); time.sleep(0.4)
    open(a.profile + "/data/history", "a").write("https://old.test/\tLong ago\t1000000\n")
    a.key("ctrl+shift+delete", "enter"); time.sleep(0.2); assert "Page one" in a.saved("history"), "it cleared without asking"
    a.key("down", "enter"); wait(lambda: "Page one" not in a.saved("history"), "the last hour to go")
    assert "Long ago" in a.saved("history"), "it cleared too much"; a.quit()

def test_clearing_cookies_signs_out():
    a = Artery(BASE + "/cookie"); wait(lambda: "/cookie" in paths(), "the page"); time.sleep(0.8)
    a.key("ctrl+shift+delete", "down", "down", "enter", "down", "enter"); time.sleep(0.8); seen.clear(); a.open("/one"); wait(lambda: said("one shown"), "page one")
    assert any("kept=yes" in h.get("Cookie", "") for _, h in seen), "clearing history took the cookies too"
    a.key("ctrl+shift+delete", "down", "down", "down", "enter", "down", "enter"); time.sleep(0.8); seen.clear(); a.open("/two"); wait(lambda: said("two shown"), "page two")
    assert not any("kept=yes" in h.get("Cookie", "") for _, h in seen), "the cookie is still there"; a.quit()

def test_bookmarks_and_downloads_lists():
    a = Artery(BASE + "/one"); wait(lambda: said("one shown"), "page one"); painted(); a.key("ctrl+d"); a.open("/dl"); wait(lambda: "/dl" in paths(), "the page"); time.sleep(0.6)
    seen.clear(); a.key("ctrl+shift+o", "enter"); wait(lambda: said("one shown"), "a bookmark to open")
    a.key("ctrl+shift+o", "delete", "esc"); assert not a.saved("bookmarks"), a.saved("bookmarks")
    a.open("/dl"); time.sleep(0.8); a.click(300, 200); wait(lambda: a.saved("downloads"), "the download to be listed"); a.quit()
    a.start(); a.key("ctrl+shift+y", "delete", "esc"); a.quit()
    assert not a.saved("downloads") and len(os.listdir(a.profile + "/downloads")) == 1, "the file must stay"

def test_incap_leaves_nothing_behind():
    # Everything a program can find by the usual names points into one empty folder.
    home = tempfile.mkdtemp(prefix="artery-incap-"); env = {"HOME": home, "TMPDIR": home, **{f"XDG_{n}_HOME": f"{home}/{n.lower()}" for n in ("DATA", "CACHE", "CONFIG", "STATE")}}
    pid = testbed.ask(["run", [ARTERY, "--incap", BASE + "/keeps"], {"GTK_A11Y": "none", **env}, os.getcwd()]); started.append(pid)
    wait(lambda: said("kept capillarymark"), "the page"); time.sleep(1)
    def marks(): return [f for d, _, fs in os.walk(home) for f in (os.path.join(d, x) for x in fs) if "capillarymark" in f or b"capillarymark" in open(f, "rb").read() or f":{server.server_port}".encode() in open(f, "rb").read()]
    assert not marks(), f"while open: {marks()}"
    testbed.ask(["key", "ctrl+h"]); time.sleep(0.2); testbed.ask(["key", "ctrl+q"]); time.sleep(1.5); assert not marks(), f"after closing: {marks()}"
    left = [os.path.relpath(os.path.join(d, x), home) for d, _, fs in os.walk(home) for x in fs]; print("     left on disk:", left)
    assert not any(n.endswith(("history", "tabs", "cookies.sqlite", "settings", "downloads")) for n in left), left

def test_plain_pages_are_readable():
    from PIL import Image
    a = Artery(BASE + "/plain"); wait(lambda: "/plain" in paths(), "the page"); time.sleep(1.2)
    shot = f"{a.profile}/shot.png"; testbed.ask(["shot", shot]); assert Image.open(shot).convert("RGB").getpixel((600, 500)) == (255, 255, 255), "a page without colours of its own should be white"; a.quit()


def form():
    a = Artery(BASE + "/form"); wait(lambda: said("form ready"), "the form"); painted(); return a

def name_it(a, text, *then):
    """Ctrl+Space, a name, and then what to press."""
    a.key("ctrl+space"); time.sleep(0.35)
    if text: a.type(text); time.sleep(0.15)
    if then: a.key(*then)

def test_names_press_buttons_from_a_text_box():
    a = form(); a.type("me"); wait(lambda: said("key e"), "typing in the box"); seen.clear()
    name_it(a, "done", "enter"); wait(lambda: said("sent me Chad false"), "Done to be pressed")
    assert not any(k.startswith("key ") and k != "key Control" for k in says()), f"keys reached the page: {says()}"
    seen.clear(); name_it(a, "", "enter"); wait(lambda: said("sent me"), "the form's own button, with nothing typed")
    a.type("!"); wait(lambda: said("key !"), "the page to have the keyboard back"); a.quit()

def test_names_wait_for_a_busy_page():
    PAGES["/busy"] = f"<title>Busy</title>{SAY}<body><button onclick=\"say('pressed one')\">Only</button><button onclick=\"say('pressed two')\">Twin</button><button onclick=\"say('pressed two')\">Twin</button><script>addEventListener('pageshow',()=>say('busy ready'));onkeydown=()=>{{const t=Date.now();while(Date.now()-t<1200);}}</script>"
    a = Artery(BASE + "/busy"); wait(lambda: said("busy ready"), "the page"); painted()
    a.key("ctrl+space"); a.type("only"); a.key("enter"); wait(lambda: said("pressed one"), "Enter to be kept until the page answers"); time.sleep(0.3)
    a.key("ctrl+space"); a.type("twin"); a.key("enter"); time.sleep(2); assert not said("pressed two"), "it should show both first"
    a.key("enter"); wait(lambda: said("pressed two"), "the highlighted one"); a.quit()

def test_names_arrows_and_tab_choose_between_matches():
    a = form()
    for keys, row in ((["enter"], 1), (["right", "enter"], 2), (["down", "enter"], 3), (["down", "right", "enter"], 4), (["tab", "tab", "enter"], 3), (["shift+tab", "enter"], 4), (["right", "down", "up", "enter"], 2)):
        seen.clear(); name_it(a, "pick", *keys); wait(lambda: said("row "), f"{keys}"); assert said(f"row {row}"), (keys, says())
    a.quit()

def test_names_find_icons_and_what_is_below():
    a = form(); name_it(a, "more", "enter"); wait(lambda: said("pressed more"), "an icon button by its hidden name")
    name_it(a, "far"); time.sleep(0.7); a.key("enter"); wait(lambda: said("pressed far"), "a button far down the page"); a.quit()

def test_names_fill_in_a_form():
    a = form(); name_it(a, "i agree", "shift+enter"); wait(lambda: said("ticked true"), "the box to be ticked"); time.sleep(0.5)
    a.type("email"); time.sleep(0.15); a.key("enter"); time.sleep(0.3); a.type("you"); wait(lambda: said("key u"), "typing into the named box")
    name_it(a, "country", "enter"); time.sleep(0.8); a.key("down", "enter"); time.sleep(0.5)
    name_it(a, "done", "enter"); wait(lambda: said("sent "), "the form"); assert said("sent you Peru true"), says(); a.quit()

def test_names_never_press_the_wrong_thing():
    a = form(); seen.clear()
    for text in ("offline", "hidden", "nothing like this"): name_it(a, text, "enter"); time.sleep(0.3); a.key("esc")
    a.open("/form"); wait(lambda: said("form ready"), "the form again"); painted(); seen.clear()
    name_it(a, "delete", "backspace", "esc"); a.type("x"); wait(lambda: said("key x"), "Escape to hand the keyboard back")
    assert not said("pressed") and not said("sent"), says(); a.quit()

def test_names_notice_a_button_that_changed():
    PAGES["/swap"] = f"<title>Swap</title>{SAY}<body><button id=b onclick=\"say('pressed '+b.textContent)\">Archive</button><script>addEventListener('pageshow',()=>say('swap ready'));onblur=0;fetch('/hold').then(()=>0);setTimeout(()=>{{b.textContent='Erase'}},SWAP)</script>".replace("SWAP", "2600")
    a = Artery(BASE + "/swap"); wait(lambda: said("swap ready"), "the page"); t = time.time(); painted()
    name_it(a, "archive"); time.sleep(max(0, 2.62 - (time.time() - t))); a.key("enter"); time.sleep(0.6)
    assert not said("pressed Erase"), says(); a.quit()

def test_names_wait_for_a_button_still_to_come():
    PAGES["/late"] = f"<title>Late</title>{SAY}<body><p>wait<script>addEventListener('pageshow',()=>say('late ready'));setTimeout(()=>{{document.body.innerHTML='<button onclick=\"say(1+`st`)\">Finish</button>';say('it came')}},2500)</script>"
    a = Artery(BASE + "/late"); wait(lambda: said("late ready"), "the page"); painted(); name_it(a, "finish")
    wait(lambda: said("it came"), "the button"); time.sleep(1.3); a.key("enter"); wait(lambda: said("1st"), "the button to be highlighted and pressed"); a.quit()

def test_names_open_links_in_front_and_behind():
    a = form(); name_it(a, "next", "ctrl+enter"); wait(lambda: said("two shown"), "a tab behind"); time.sleep(0.3)
    seen.clear(); name_it(a, "menu", "enter"); wait(lambda: said("pressed menu"), "the first page to still be in front")
    name_it(a, "next", "enter"); wait(lambda: said("two shown"), "the link to be followed"); a.quit()
    assert a.saved("tabs").count("Page two") == 2 and a.saved("tabs").startswith("front\t0"), a.saved("tabs")

def test_names_reach_into_embedded_pages():
    a = form(); name_it(a, "accept", "enter"); wait(lambda: said("pressed inside"), "a button in an embedded page"); a.quit()

def test_shortcut_sheet_opens_and_goes_away():
    a = form(); seen.clear(); a.key("ctrl+slash"); time.sleep(0.4); a.key("z"); time.sleep(0.2); assert not said("key z"), "the sheet should take the key"
    a.type("y"); wait(lambda: said("key y"), "the keyboard to return")
    a.key("ctrl+slash"); time.sleep(0.3); a.key("ctrl+t"); time.sleep(0.4); a.quit()

if __name__ == "__main__":
    server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), Pages); server.daemon_threads = True
    BASE = f"http://127.0.0.1:{server.server_port}"
    threading.Thread(target=server.serve_forever, daemon=True).start()
    failed = 0
    tests = [(n[5:], f) for n, f in list(globals().items()) if n.startswith("test_") and (not sys.argv[1:] or any(w in n for w in sys.argv[1:]))]
    for name, f in tests:
        seen.clear(); t = time.time()
        try: f(); print(f"ok   {name}  ({time.time() - t:.1f}s)", flush=True)
        except Exception as e:
            failed += 1; print(f"FAIL {name}: {e!r}", flush=True)
            testbed.ask(["shot", f"/{tempfile.gettempdir()}/artery-fail-{name}.png"]); [os.kill(p, 9) for p in started if os.path.exists(f"/proc/{p}")]; time.sleep(0.5)
    print(f"{len(tests) - failed} of {len(tests)} passed"); sys.exit(failed > 0)
