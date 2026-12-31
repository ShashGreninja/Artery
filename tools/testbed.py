#!/usr/bin/env python3
"""A private display for testing Artery.

Runs a headless GNOME compositor on its own message bus, so tests never touch
the real desktop's windows, keyboard or pointer.

  testbed.py serve [WxH]         start it; stays in the foreground
  testbed.py run CMD...          start a program on it (prints its pid)
  testbed.py key ctrl+t          press a key combination
  testbed.py hold ctrl 1|0       hold or release a modifier
  testbed.py type "some text"    type text
  testbed.py click X Y [button]  click at a position
  testbed.py scroll N            scroll by N wheel steps
  testbed.py shot FILE.png       save a screenshot
  testbed.py stop                shut it down
"""
import json, os, signal, socket, subprocess, sys, time

RUN = os.environ.get("ARTERY_TESTBED", os.path.join(os.environ.get("XDG_RUNTIME_DIR", "/tmp"), "artery-testbed"))
SOCK = RUN + ".sock"
DISPLAY_NAME = os.path.basename(RUN)
MODS = {"ctrl": 0xFFE3, "shift": 0xFFE1, "alt": 0xFFE9, "super": 0xFFEB}
KEYS = {"enter": 0xFF0D, "esc": 0xFF1B, "tab": 0xFF09, "backspace": 0xFF08, "delete": 0xFFFF,
        "up": 0xFF52, "down": 0xFF54, "left": 0xFF51, "right": 0xFF53, "space": 0x20,
        "pageup": 0xFF55, "pagedown": 0xFF56, "home": 0xFF50, "end": 0xFF57,
        "plus": 0x2B, "slash": 0x2F, "minus": 0x2D, **{f"f{i}": 0xFFBD + i for i in range(1, 13)}}
BUTTONS = {"left": 0x110, "right": 0x111, "middle": 0x112}


def serve(size):
    """Re-executes itself inside a private bus, then answers requests."""
    if os.environ.get("ARTERY_TESTBED_INNER") != "1":
        env = dict(os.environ, ARTERY_TESTBED_INNER="1")
        os.execvpe("dbus-run-session", ["dbus-run-session", "--", sys.executable, os.path.abspath(__file__), "serve", size], env)
    from gi.repository import Gio, GLib
    mutter = subprocess.Popen(["mutter", "--headless", "--wayland", "--no-x11", "--wayland-display", DISPLAY_NAME,
                               "--virtual-monitor", size], stdout=subprocess.DEVNULL, stderr=open(RUN + ".log", "w"))
    bus = Gio.bus_get_sync(Gio.BusType.SESSION)

    def call(name, path, iface, method, args=None):
        return bus.call_sync(name, path, iface, method, args, None, 0, 5000, None)

    for _ in range(100):
        try:
            rd = call("org.gnome.Mutter.RemoteDesktop", "/org/gnome/Mutter/RemoteDesktop",
                      "org.gnome.Mutter.RemoteDesktop", "CreateSession").unpack()[0]
            break
        except GLib.Error:
            time.sleep(0.1)
    else:
        sys.exit("the compositor did not start; see " + RUN + ".log")
    RD, RS = "org.gnome.Mutter.RemoteDesktop", "org.gnome.Mutter.RemoteDesktop.Session"
    SC = "org.gnome.Mutter.ScreenCast"
    sid = bus.call_sync(RD, rd, "org.freedesktop.DBus.Properties", "Get", GLib.Variant("(ss)", (RS, "SessionId")), None, 0, 5000, None).unpack()[0]
    cast = call(SC, "/org/gnome/Mutter/ScreenCast", SC, "CreateSession", GLib.Variant("(a{sv})", ({"remote-desktop-session-id": GLib.Variant("s", sid)},))).unpack()[0]
    stream = call(SC, cast, SC + ".Session", "RecordMonitor", GLib.Variant("(sa{sv})", ("", {"cursor-mode": GLib.Variant("u", 1)}))).unpack()[0]
    node = []
    loop = GLib.MainContext.default()
    bus.signal_subscribe(SC, SC + ".Stream", "PipeWireStreamAdded", stream, None, 0, lambda *a: node.append(a[5].unpack()[0]))
    call(RD, rd, RS, "Start")
    end = time.time() + 5
    while not node and time.time() < end:
        loop.iteration(False); time.sleep(0.01)

    def press(sym, down):
        call(RD, rd, RS, "NotifyKeyboardKeysym", GLib.Variant("(ub)", (sym, down)))
        time.sleep(0.012)

    def handle(req):
        op, a = req[0], req[1:]
        if op == "run":
            env = dict(os.environ, WAYLAND_DISPLAY=DISPLAY_NAME, GDK_BACKEND="wayland", **req[2])
            env.pop("DISPLAY", None); env.pop("ARTERY_TESTBED_INNER", None)
            p = subprocess.Popen(a[0], env=env, stdout=open(RUN + ".out", "a"), stderr=subprocess.STDOUT, start_new_session=True, cwd=req[3])
            return p.pid
        if op == "key":
            parts = a[0].lower().split("+")
            last = parts[-1]
            syms = [MODS[p] for p in parts[:-1]] + [KEYS.get(last) or MODS.get(last) or ord(last)]
            for s in syms: press(s, True)
            for s in reversed(syms): press(s, False)
        elif op == "type":
            for ch in a[0]:
                sym = ord(ch) if ord(ch) < 256 else 0x1000000 + ord(ch)
                press(sym, True); press(sym, False)
        elif op == "hold":
            press(MODS[a[0]], bool(int(a[1])))
        elif op in ("click", "move"):
            call(RD, rd, RS, "NotifyPointerMotionAbsolute", GLib.Variant("(sdd)", (stream, float(a[0]), float(a[1]))))
            time.sleep(0.05)
            if op == "click":
                b = BUTTONS[a[2] if len(a) > 2 else "left"]
                for down in (True, False):
                    call(RD, rd, RS, "NotifyPointerButton", GLib.Variant("(ib)", (b, down))); time.sleep(0.03)
        elif op == "scroll":
            n = int(a[0])
            for _ in range(abs(n)):
                call(RD, rd, RS, "NotifyPointerAxisDiscrete", GLib.Variant("(ui)", (0, 1 if n > 0 else -1))); time.sleep(0.02)
        elif op == "shot":
            # A still screen sends no frames, so nudge the pointer to get one.
            p = subprocess.Popen(["gst-launch-1.0", "-q", "pipewiresrc", f"path={node[0]}", "num-buffers=2", "!", "videoconvert",
                                  "!", "pngenc", "snapshot=false", "!", "multifilesink", f"location={a[0]}"], stderr=subprocess.DEVNULL)
            x = 0
            while p.poll() is None and x < 80:
                call(RD, rd, RS, "NotifyPointerMotionRelative", GLib.Variant("(dd)", (1.0 if x % 2 else -1.0, 0.0))); x += 1; time.sleep(0.05)
            if p.poll() is None: p.kill(); return "timed out"
        return "ok"

    # The first key press and click on a new display are lost, so spend them on nothing.
    handle(["key", "shift"]); handle(["click", 5, 5])

    if os.path.exists(SOCK): os.unlink(SOCK)
    srv = socket.socket(socket.AF_UNIX); srv.bind(SOCK); os.chmod(SOCK, 0o600); srv.listen(4)
    print("ready", DISPLAY_NAME, "node", node, flush=True)
    while mutter.poll() is None:
        c, _ = srv.accept()
        with c, c.makefile("rw") as f:
            try:
                req = json.loads(f.readline())
                if req[0] == "stop":
                    f.write('"ok"\n'); break
                f.write(json.dumps(handle(req)) + "\n")
            except Exception as e:
                f.write(json.dumps("error: %r" % e) + "\n")
    os.unlink(SOCK); mutter.terminate(); mutter.wait()


def ask(req):
    s = socket.socket(socket.AF_UNIX); s.connect(SOCK)
    with s, s.makefile("rw") as f:
        f.write(json.dumps(req) + "\n"); f.flush()
        return json.loads(f.readline())


if __name__ == "__main__":
    if len(sys.argv) < 2: sys.exit(__doc__)
    op, args = sys.argv[1], sys.argv[2:]
    if op == "serve":
        serve(args[0] if args else "1280x800")
    elif op == "run":
        env = {}
        while args and "=" in args[0] and not args[0].startswith(("/", ".")):
            k, v = args.pop(0).split("=", 1); env[k] = v
        print(ask(["run", args, env, os.getcwd()]))
    else:
        if op == "shot": args[0] = os.path.abspath(args[0])
        r = ask([op, *args]); r == "ok" or print(r)
