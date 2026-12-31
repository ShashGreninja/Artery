#!/usr/bin/env python3
"""Compares Artery with other browsers on this machine.

  tools/testbed.py serve &
  bench/bench.py start  [RUNS]   launch to first pixels, empty window
  bench/bench.py page   [RUNS]   launch to a local page fully loaded
  bench/bench.py typed  [RUNS]   Enter to a local page fully loaded, after typing its address by hand
  bench/bench.py idle   [RUNS]   the same, after a spare graphics chip has powered down
  bench/bench.py browse [RUNS]   time per page over a chain of local pages
  bench/bench.py script [RUNS]   a small JavaScript and layout workload
  bench/bench.py memory [RUNS]   memory of all processes: empty window, then five tabs
  bench/bench.py size            what is on disk

Every browser gets its own fresh profile, prepared by one unmeasured launch. Runs are
interleaved, so drift hits everyone alike. Files are already in the disk cache.
Laptops with two graphics chips power the spare one down when idle, and waking it takes
over a second, so it is held awake except in "idle".
Never run two of these at once.
Results go to bench/results/NAME.json.
"""
import glob, http.server, json, os, re, shutil, signal, statistics, subprocess, sys, tempfile, threading, time, urllib.parse

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE + "/../tools"); import testbed
WORK = tempfile.mkdtemp(prefix="artery-bench-")
DISPLAY = os.path.basename(os.environ.get("ARTERY_TESTBED", "artery-testbed"))
SERVO = next(iter(glob.glob(HERE + "/rivals/servo/**/servoshell", recursive=True) + glob.glob(HERE + "/rivals/servo/**/servo", recursive=True)), None)
SERVO = SERVO if SERVO and os.path.isfile(SERVO) else None

# Without these Firefox opens a privacy notice tab, or offers safe mode after being stopped.
FIREFOX = """user_pref("datareporting.policy.dataSubmissionEnabled", false);
user_pref("browser.aboutwelcome.enabled", false);
user_pref("browser.shell.checkDefaultBrowser", false);
user_pref("toolkit.startup.max_resumed_crashes", -1);
user_pref("browser.sessionstore.resume_from_crash", false);
"""

def spare_chip():
    """Power state file and device of a graphics chip that can sleep, if there is one."""
    for card in sorted(glob.glob("/sys/class/drm/renderD*")):
        d = os.path.realpath(card + "/device")
        try: boot, state = open(d + "/boot_vga").read().strip(), open(d + "/power/runtime_status").read().strip()
        except OSError: continue
        if boot == "0" and state != "unsupported": return d + "/power/runtime_status", "/dev/dri/" + os.path.basename(card)

def wait_for_sleep():
    end = time.time() + 45
    while open(SPARE[0]).read().strip() != "suspended":
        if time.time() > end: raise SystemExit("the spare graphics chip did not power down")
        time.sleep(0.2)

def commands():
    p = lambda n: os.path.join(WORK, n)
    all = {
        "artery": lambda urls: [HERE + "/../build/artery", "--profile", p("artery"), *urls],
        "chrome": lambda urls: ["/opt/google/chrome/chrome", "--user-data-dir=" + p("chrome"), "--no-first-run", "--no-default-browser-check",
                                "--password-store=basic", "--ozone-platform=wayland", *(urls or ["about:blank"])],
        "firefox": lambda urls: ["/usr/lib64/firefox/firefox", "--no-remote", "--profile", p("firefox"), *(urls or ["about:blank"])],
    }
    if SERVO: all["servo"] = lambda urls: [SERVO, "--config-dir", p("servo"), *(urls or ["about:blank"])]
    os.makedirs(p("firefox"), exist_ok=True); open(p("firefox/user.js"), "w").write(FIREFOX)
    only = os.environ.get("ONLY")
    return {k: v for k, v in all.items() if not only or k in only.split(",")}


def launch(cmd, debug=False):
    env = dict(os.environ, WAYLAND_DISPLAY=DISPLAY, GDK_BACKEND="wayland", MOZ_ENABLE_WAYLAND="1", GTK_A11Y="none", PULSE_SINK="artery_silent", LIBVA_MESSAGING_LEVEL="0")
    env.pop("DISPLAY", None)
    if debug: env["WAYLAND_DEBUG"] = "1"
    return subprocess.Popen(cmd, env=env, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE if debug else subprocess.DEVNULL, start_new_session=True, cwd=WORK)

def tree(root):
    kids = {}
    for d in glob.glob("/proc/[0-9]*/stat"):
        try: f = open(d).read()
        except OSError: continue
        kids.setdefault(int(f.rsplit(")", 1)[1].split()[1]), []).append(int(d.split("/")[2]))
    out, todo = [], [root]
    while todo:
        p = todo.pop(); out.append(p); todo += kids.get(p, [])
    return out

def stop(p):
    pids = tree(p.pid)
    p.terminate()
    try: p.wait(4)
    except subprocess.TimeoutExpired: pass
    for q in pids:
        try: os.kill(q, signal.SIGKILL)
        except ProcessLookupError: pass
    p.wait()
    if p.stderr: p.stderr.close()
    time.sleep(0.3)

def first_pixels(cmd):
    """Milliseconds until the program commits its first buffer to a window."""
    t = time.perf_counter(); p = launch(cmd, True)
    window, result = False, None
    timer = threading.Timer(15, p.kill); timer.start()
    held = set()
    for raw in p.stderr:
        now = time.perf_counter()
        line = raw.decode("utf-8", "replace")
        if "get_toplevel(" in line: window = True
        m = re.search(r"wl_surface[@#](\d+)\.(attach|commit)\((\w*)", line)
        if not m: continue
        if m[2] == "attach":
            held.discard(m[1]) if m[3].startswith("nil") else held.add(m[1])
        elif window and m[1] in held:
            result = (now - t) * 1000; break
    timer.cancel()
    threading.Thread(target=lambda e=p.stderr: [None for _ in iter(lambda: _drain(e), b"")], daemon=True).start()
    stop(p)
    return result

def _drain(e):
    try: return e.read(65536)
    except (ValueError, OSError): return b""

# ---- local pages

CELLS = "".join(f"<div class=c><h3>Item {i}</h3><p>{'Lorem ipsum dolor sit amet, consectetur. ' * 4}</p></div>" for i in range(400))
STYLE = "<style>body{font:15px sans-serif;margin:20px}.g{display:grid;grid-template-columns:repeat(4,1fr);gap:12px}.c{border:1px solid #ccc;border-radius:8px;padding:10px;box-shadow:0 1px 4px #0003}</style>"
CHAIN = 20
WORKLOAD = """<title>script</title><div id=d></div><script>
const t0=performance.now();let h=0;for(let i=0;i<3e7;i++){h=(h*31+i)|0}
const a=Array.from({length:3e5},(_,i)=>(i*7919)%1000003);a.sort((x,y)=>x-y);
const m=new Map;for(let i=0;i<3e5;i++)m.set('k'+i,i);let s=0;for(const v of m.values())s+=v;
const t1=performance.now();
for(let r=0;r<20;r++){d.innerHTML=Array.from({length:1500},(_,i)=>'<span>'+(i*r)+' </span>').join('');s+=d.offsetHeight}
const t2=performance.now();fetch('/report?'+(t1-t0)+','+(t2-t1)+','+(h+s))</script>"""

class Pages(http.server.BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"
    marks = []; ready = threading.Condition()
    def log_message(self, *a): pass
    def do_GET(self):
        u = urllib.parse.urlparse(self.path)
        if u.path == "/report":
            with Pages.ready: Pages.marks.append((time.perf_counter(), u.query)); Pages.ready.notify_all()
            body = "ok"
        elif u.path == "/heavy": body = f"<!doctype html><title>heavy</title>{STYLE}<div class=g>{CELLS}</div><script>onload=()=>requestAnimationFrame(()=>setTimeout(()=>fetch('/report?done')))</script>"
        elif u.path == "/chain":
            n = int(u.query)
            go = f"location.replace('/chain?{n + 1}')" if n < CHAIN else "fetch('/report?end')"
            if n == 0: go = "fetch('/report?begin').then(()=>{" + go + "})"
            body = f"<!doctype html><title>{n}</title>{STYLE}<div class=g>{CELLS}</div><script>onload=()=>requestAnimationFrame(()=>setTimeout(()=>{{{go}}}))</script>"
        elif u.path == "/script": body = WORKLOAD
        elif u.path == "/tab": body = f"<!doctype html><title>tab</title>{STYLE}<div class=g>{CELLS}</div><script>onload=()=>fetch('/report?tab{u.query}')</script>"
        else: body = ""
        data = body.encode()
        try:
            self.send_response(200); self.send_header("Content-Type", "text/html; charset=utf-8"); self.send_header("Content-Length", str(len(data))); self.end_headers(); self.wfile.write(data)
        except OSError: pass

def reports(n, seconds):
    with Pages.ready:
        return Pages.ready.wait_for(lambda: len(Pages.marks) >= n, seconds) and list(Pages.marks)

def page_ms(make):
    Pages.marks.clear(); t = time.perf_counter(); p = launch(make([BASE + "/heavy"]))
    r = reports(1, 20); stop(p)
    return (r[0][0] - t) * 1000 if r else None

def typed_ms(make):
    """The first page of a session: open the browser, type an address at 60 words a minute, press Enter."""
    Pages.marks.clear(); p = launch(make([])); time.sleep(2.5)
    testbed.ask(["key", "ctrl+l"]); time.sleep(0.2)
    for ch in BASE[7:] + "/heavy": testbed.ask(["type", ch]); time.sleep(0.12)
    t = time.perf_counter(); testbed.ask(["key", "enter"]); r = reports(1, 8); stop(p)
    return (r[0][0] - t) * 1000 if r else None

def idle_ms(make):
    wait_for_sleep(); return page_ms(make)

def browse_ms(make):
    Pages.marks.clear(); p = launch(make([BASE + "/chain?0"])); r = reports(2, 25); stop(p)
    return (r[1][0] - r[0][0]) * 1000 / CHAIN if r else None

def script_ms(make):
    Pages.marks.clear(); p = launch(make([BASE + "/script"])); r = reports(1, 20); stop(p)
    return [float(x) for x in r[0][1].split(",")[:2]] if r else None

def pss(pid):
    total = 0
    for q in tree(pid):
        try: total += int(re.search(r"^Pss:\s+(\d+)", open(f"/proc/{q}/smaps_rollup").read(), re.M)[1])
        except (OSError, TypeError): pass
    return total / 1024

def memory_mb(make):
    p = launch(make([])); time.sleep(5); empty = pss(p.pid); stop(p)
    if make([])[0] == SERVO: return [empty, None]      # takes a single address
    Pages.marks.clear(); p = launch(make([f"{BASE}/tab?{i}" for i in range(5)]))
    if "artery" in make([])[0]:                        # loads a tab when it is first looked at
        time.sleep(1.5)
        for i in range(1, 6): subprocess.run([sys.executable, HERE + "/../tools/testbed.py", "key", f"ctrl+{i}"]); time.sleep(0.6)
    done = reports(5, 15); time.sleep(5); five = pss(p.pid); stop(p)
    loaded = {q for _, q in done or Pages.marks}
    if len(loaded) != 5: print("only loaded", sorted(loaded), make([])[0]); five = None
    return [empty, five]

# ---- reporting

def measure(name, fn, runs, parts=None):
    makers = commands(); got = {b: [] for b in makers}
    for b, make in makers.items():        # one unmeasured launch builds each profile
        p = launch(make([])); time.sleep(3); stop(p)
    for _ in range(runs):
        for b, make in makers.items():
            v = fn(make)
            if v is not None: got[b].append(v)
    out = {}
    for b, vs in got.items():
        for i, part in enumerate(parts or [""]):
            xs = [x for x in (v[i] if parts else v for v in vs) if x is not None]
            key = f"{b} {part}".strip()
            if not xs: print(f"{key:24} did not run"); out[key] = None; continue
            out[key] = {"median": statistics.median(xs), "min": min(xs), "max": max(xs), "runs": xs}
            print(f"{key:24} median {statistics.median(xs):8.1f}   min {min(xs):8.1f}   max {max(xs):8.1f}   ({len(xs)} runs)")
    os.makedirs(HERE + "/results", exist_ok=True)
    json.dump(out, open(f"{HERE}/results/{name}.json", "w"), indent=1)

def folder_mb(path):
    return int(subprocess.run(["du", "-sLk", path], capture_output=True, text=True).stdout.split()[0]) / 1024

if __name__ == "__main__":
    what = sys.argv[1] if len(sys.argv) > 1 else sys.exit(__doc__)
    runs = int(sys.argv[2]) if len(sys.argv) > 2 else 5
    server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), Pages); server.daemon_threads = True
    BASE = f"http://127.0.0.1:{server.server_port}"; threading.Thread(target=server.serve_forever, daemon=True).start()
    SPARE = spare_chip()
    awake = os.open(SPARE[1], os.O_RDWR) if SPARE and what != "idle" else None
    try:
        if what == "idle" and not SPARE: sys.exit("no spare graphics chip here")
        if what == "start": measure("start", lambda m: first_pixels(m([])), runs)
        elif what == "page": measure("page", page_ms, runs)
        elif what == "typed": measure("typed", typed_ms, runs)
        elif what == "idle": measure("idle", idle_ms, runs)
        elif what == "browse": measure("browse", browse_ms, runs)
        elif what == "script": measure("script", script_ms, runs, ["compute", "layout"])
        elif what == "memory": measure("memory", memory_mb, runs, ["empty", "five tabs"])
        elif what == "size":
            sizes = {"artery": (os.path.getsize(HERE + "/../build/artery") + os.path.getsize(HERE + "/../build/pages/libartery-page.so")) / 1048576, "chrome": folder_mb("/opt/google/chrome"), "firefox": folder_mb("/usr/lib64/firefox")}
            if SERVO: sizes["servo"] = folder_mb(HERE + "/rivals/servo")
            sizes["system WebKitGTK, used by artery"] = sum(os.path.getsize(os.path.realpath(f)) for f in ("/usr/lib64/libwebkitgtk-6.0.so.4", "/usr/lib64/libjavascriptcoregtk-6.0.so.1")) / 1048576 + folder_mb("/usr/libexec/webkitgtk-6.0")
            for k, v in sizes.items(): print(f"{k:36} {v:8.1f} MB")
            json.dump(sizes, open(HERE + "/results/size.json", "w"), indent=1)
        else: sys.exit(__doc__)
    finally: shutil.rmtree(WORK, ignore_errors=True)
