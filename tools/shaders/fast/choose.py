#!/usr/bin/env python3
"""Writes a list for o2n_fast.py (fast_shaders.tsv) for any game: every shader of
a work folder is compiled as the pack has it and with each of the compiler's
orders (O2N_UAM_FAST), and the cheapest one that needs no more registers is
listed. The text stays the game's own (g): the picture is the same. A build
with a timing hazard (o2n_timing.py) is never listed.

usage: choose.py --uam <o2n-uam> [-j N] [--only <file of keys>] <work dir> <list>"""
import collections
import concurrent.futures as cf
import gzip
import hashlib
import json
import os
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, ".."), os.path.join(HERE, "..", "..", "host")]
import o2n_fast  # noqa: E402
import o2n_timing as T  # noqa: E402

WAIT = 0.25  # other warps fill most of the time one waits for a result
LATENCY = (("Tex", 40), ("Tld", 40), ("Txd", 60), ("Tmml", 40), ("Ld", 30), ("Mufu", 12), ("Ipa", 12))


def cost(path):
    """(cycles, registers) of one pass through the code, or None with a hazard."""
    insns, outputs = T.load(T.shared_decoder(), path)
    while insns and insns[-1].name != "Exit":  # the padding after the end
        insns.pop()
    if T.Check(insns, outputs).hazards:
        return None
    issue, wait, now, ready, top = 0, 0, 0, [0] * 6, 0
    for i in insns:
        late = max([ready[b] - now for b in range(6) if i.waits >> b & 1] + [0])
        now += late
        wait += late
        lat = next((c for n, c in LATENCY if i.name.startswith(n)), 14)
        for b in (i.result, i.operands):
            if b < 6:
                ready[b] = now + (lat if b == i.result else 10)
        now += i.stall
        issue += i.stall
        top = max([top] + [r + 1 for r in list(i.writes) + list(i.reads) if r < T.ZERO_REG])
    return issue + WAIT * wait, top


def one(job):
    key, work, uam = job
    try:
        with gzip.open(os.path.join(work, "glsl", key + ".glsl.gz"), "rb") as f:
            src = f.read()
        with open(os.path.join(work, "glsl", key + ".json"), encoding="utf-8") as f:
            stage = o2n_fast.STAGE[json.load(f)["stage"]]
    except (OSError, ValueError, KeyError) as e:
        return key, None, str(e), None, None
    with tempfile.TemporaryDirectory() as d:
        p = os.path.join(d, "s.glsl")
        with open(p, "wb") as f:
            f.write(src)

        def run(name):
            env = dict(os.environ, UAM_RA_RETRIES="16")
            if name:
                env.update(O2N_UAM_FAST="1", **o2n_fast.flags(name))
            r = subprocess.run([uam, "-s", stage, "-o", p + ".o", p], capture_output=True, env=env, timeout=900)
            try:
                return None if r.returncode else cost(p + ".o")
            except (ValueError, KeyError):
                return None

        base = run("")
        if not base:
            return key, None, "the pack's build was not measured", None, None
        room = max(8, (base[1] + 7) // 8 * 8)
        got = {n: run(n) for n in dict.fromkeys(("o", "fo", "f%d" % max(8, room - 8), "f%d" % room))}
    good = [(c[0], n) for n, c in got.items() if c and c[1] <= room and c[0] < base[0] * 0.99]
    return key, hashlib.sha1(src).hexdigest()[:8], "", base, min(good) if good else None


def main(argv):
    opt, pos, it = {"-j": str(os.cpu_count() or 2)}, [], iter(argv)
    for a in it:
        if a in ("--uam", "-j", "--only"):
            opt[a] = next(it)
        else:
            pos.append(a)
    if len(pos) != 2 or "--uam" not in opt:
        raise SystemExit(__doc__)
    work, dest = pos
    keys = sorted(f[:-8] for f in os.listdir(os.path.join(work, "glsl")) if f.endswith(".glsl.gz"))
    if "--only" in opt:
        with open(opt["--only"], encoding="utf-8") as f:
            only = set(f.read().split())
        keys = [k for k in keys if k in only]
    rows, bad, n, was, now = [], collections.Counter(), 0, 0, 0
    with cf.ProcessPoolExecutor(int(opt["-j"])) as ex:
        for key, sha, why, base, best in ex.map(one, [(k, work, opt["--uam"]) for k in keys], chunksize=4):
            n += 1
            if n % 500 == 0:
                print("%d of %d" % (n, len(keys)), flush=True)
            if sha is None:
                bad[why[:50]] += 1
                continue
            was += base[0]
            now += best[0] if best else base[0]
            if best:
                rows.append("%s %s 0=g.%s" % (key, sha, best[1]))
    with open(dest, "w", encoding="utf-8") as f:
        f.write("# Made by tools/shaders/fast/choose.py; read by o2n_fast.py.\n" + "\n".join(rows) + "\n")
    print("%d shaders, %d listed, estimated cycles %.1f%% less; left out: %s" % (
        len(keys), len(rows), 100 - 100 * now / max(was, 1), dict(bad)))


if __name__ == "__main__":
    main(sys.argv[1:])
