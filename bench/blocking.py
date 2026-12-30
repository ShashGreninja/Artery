#!/usr/bin/env python3
"""Time from starting to load a real site until it reports finished, blocking on and off.

  bench/blocking.py BINARY [RUNS]

BINARY is an Artery that prints "EV load STAGE" for each load event. Every load uses a
fresh profile. Real sites vary from minute to minute, so runs are interleaved.
"""
import json, os, shutil, statistics, sys, tempfile, threading, time
binary, runs = os.path.abspath(sys.argv[1]), int(sys.argv[2]) if len(sys.argv) > 2 else 3
import bench
SITES = ["www.theguardian.com", "www.dailymail.co.uk", "www.independent.co.uk"]
LIMIT = 20

def load(site, blocking):
    d = tempfile.mkdtemp(dir=bench.WORK); os.makedirs(d + "/data")
    if not blocking: open(d + "/data/settings", "w").write(f"allow\t{site}\n")
    p = bench.launch([binary, "--profile", d, "https://" + site], True)   # stderr as a pipe
    begun = done = None; timer = threading.Timer(LIMIT, p.terminate); timer.start()
    for raw in p.stderr:
        if b"EV load 0" in raw and not begun: begun = time.perf_counter()
        if b"EV load 3" in raw: done = time.perf_counter(); break
    timer.cancel()
    threading.Thread(target=lambda: [None for _ in iter(lambda: bench._drain(p.stderr), b"")], daemon=True).start()
    if done: time.sleep(1); mb = bench.pss(p.pid)
    bench.stop(p); shutil.rmtree(d, ignore_errors=True)
    return ((done - begun), mb) if done else None

out = {}
for _ in range(runs):
    for site in SITES:
        for on in (True, False): out.setdefault(f"{site} {'on' if on else 'off'}", []).append(load(site, on))
for k, v in out.items():
    ok = [x for x in v if x]
    print(f"{k:30}", f"{statistics.median(x[0] for x in ok):5.2f} s  {statistics.median(x[1] for x in ok):5.0f} MB  " if ok else "", f"{len(ok)} of {len(v)} finished;", [round(x[0], 2) if x else None for x in v])
json.dump(out, open(bench.HERE + "/results/blocking.json", "w"), indent=1)
