#!/bin/sh
# One program on both script engines: output, errors, exit status and times. Needs python3.
#   tools/slow/compare.sh [OPTIONS] PACKAGE [ARGS]        --help says the rest
here=$(cd "$(dirname "$0")" && pwd -P)
exec python3 -I - "$here/../.." "$@" <<'EOF'
import argparse, json, os, re, shutil, subprocess, sys, tempfile, time

ABOUT = """Builds PACKAGE twice with --release, once with its scripts on QuickJS (as it runs today) and
once with them compiled, runs both several times with the same ARGS and compares what they say.
Use it only on a program that is safe to run several times and ends by itself.

PACKAGE is a directory or a .dado file, as `dado build` takes it. Everything after PACKAGE goes to
the program. Nothing is sent anywhere: the log is a file on this machine, holding names, places,
counts and times, and the ARGS you gave; never script text or what the program printed.

exit status: 0 the same   1 they differ   2 no comparison (the reason is printed)
             3 not compiled: something in the scripts is not supported yet (all of it is listed)
"""
NAMES = ("output", "errors", "status")

root = os.path.abspath(sys.argv[1])
ap = argparse.ArgumentParser(prog="compare.sh", description=ABOUT,
                             formatter_class=argparse.RawDescriptionHelpFormatter)
ap.add_argument("--cc", help="the C compiler, such as gcc (default: the one `dado build` uses)")
ap.add_argument("--build-flag", action="append", default=[], metavar="FLAG",
                help="one more word for `dado build`, such as --build-flag=-DNAME=1; repeatable")
ap.add_argument("--ignore", action="append", default=[], metavar="REGEX",
                help="leave out printed lines that match, such as timings; repeatable")
ap.add_argument("--stdin", metavar="FILE", help="what each run reads (default: nothing)")
ap.add_argument("--runs", type=int, default=3, help="runs on each engine (default 3)")
ap.add_argument("--timeout", type=int, default=600, help="seconds a run may take (default 600)")
ap.add_argument("--log", metavar="FILE",
                help="where to add the records (default: DADO_SCRIPT_LOG, else dados-log.jsonl "
                     "in DADO_BUILD_DIR, else in this directory); off: nowhere")
ap.add_argument("--keep", metavar="DIR", help="leave both programs and their first outputs in DIR")
ap.add_argument("package", metavar="PACKAGE")
ap.add_argument("args", metavar="ARGS", nargs=argparse.REMAINDER)
opt = ap.parse_args(sys.argv[2:])

package = os.path.abspath(opt.package)
args = opt.args[1:] if opt.args[:1] == ["--"] else opt.args
log = opt.log or os.environ.get("DADO_SCRIPT_LOG") or os.path.join(
    os.environ.get("DADO_BUILD_DIR") or ".", "dados-log.jsonl")
log = None if log == "off" else os.path.abspath(log)
if not os.path.exists(package):
    print(f"compare: no such package: {opt.package}", file=sys.stderr)
    sys.exit(2)
work = os.path.abspath(opt.keep) if opt.keep else tempfile.mkdtemp(prefix="compare-")
os.makedirs(work, exist_ok=True)
ignored = [re.compile(p.encode()) for p in opt.ignore]


def add(line):
    if log:
        os.makedirs(os.path.dirname(log), exist_ok=True)
        with open(log, "a") as f:
            f.write(line.rstrip("\n") + "\n")


def note(result, **more):
    add(json.dumps(dict(v=1, kind="compare", time=int(time.time()), package=package,
                        args=args, result=result, **more)))


def take(path):
    """The records written to `path`, moved to the log."""
    got = []
    if os.path.exists(path):
        with open(path, errors="replace") as f:
            for line in f:
                add(line)
                try:
                    got.append(json.loads(line))
                except ValueError:
                    pass
        os.remove(path)
    return got


def build(engine):
    records = os.path.join(work, "build.jsonl")
    env = dict(os.environ, DADO_ENGINE=engine, DADO_SCRIPT_LOG=records)
    env.pop("DADO_ENGINE_STRICT", None)
    if engine == "compiled":
        env["DADO_ENGINE_STRICT"] = "1"
    exe = os.path.join(work, engine)
    cmd = [os.path.join(root, "dado"), "build", package, "--release", "-o", exe]
    if opt.cc:
        cmd += ["--cc", opt.cc]
    print(f"compare: building on {engine}", file=sys.stderr, flush=True)
    r = subprocess.run(cmd + opt.build_flag, env=env, capture_output=True, text=True,
                       errors="replace")
    return exe if r.returncode == 0 else None, r.stdout + r.stderr, take(records)


def kept(text):
    return b"".join(l for l in text.splitlines(True) if not any(p.search(l) for p in ignored))


def run(engine, exe):
    """What every run said, and the best time."""
    records = os.path.join(work, "run.jsonl")
    said, best = [], None
    for i in range(opt.runs):
        # One compiled run is recorded, and it is not timed with the others when there are more.
        recorded = i == 0 and engine == "compiled"
        env = dict(os.environ, DADO_SCRIPT_LOG=records if recorded else "off")
        with open(opt.stdin or os.devnull, "rb") as given:
            at = time.perf_counter()
            r = subprocess.run([exe] + args, env=env, stdin=given, capture_output=True,
                               timeout=opt.timeout)
            took = (time.perf_counter() - at) * 1000
        if opt.keep and i == 0:
            for name, text in (("out", r.stdout), ("err", r.stderr)):
                with open(os.path.join(work, f"{engine}.{name}"), "wb") as f:
                    f.write(text)
        if not recorded or opt.runs == 1:
            best = took if best is None else min(best, took)
        said.append((kept(r.stdout), kept(r.stderr), r.returncode))
        take(records)
    return said, best


def show(engine, value):
    if isinstance(value, bytes):
        value = value[:2000].decode(errors="replace")
    print(f"--- {engine}:\n{value}")


def first_difference(x, y):
    """Both, from the first line that differs."""
    if not isinstance(x, bytes):
        return x, y, ""
    a, b = x.splitlines(True), y.splitlines(True)
    n = next((i for i, (p, q) in enumerate(zip(a, b)) if p != q), min(len(a), len(b)))
    return b"".join(a[n:n + 20]), b"".join(b[n:n + 20]), f" from line {n + 1}"


def main():
    quickjs, said, _ = build("quickjs")
    if not quickjs:
        print(said, end="", file=sys.stderr)
        note("build failed", engine="quickjs")
        return 2
    compiled, said, records = build("compiled")
    if not compiled:
        if "not `compiled`" in said:
            print("compare: the compiler `dado` uses here cannot compile scripts (it is older than "
                  "this checkout). Run ./dado_build.sh in the toolchain's directory, then try again.",
                  file=sys.stderr)
            note("build failed", engine="compiled")
            return 2
        why = [f"{x['place']}: {x['construct']}" if x.get("place") else x["construct"]
               for r in records for x in r.get("refusals", [])]
        if not why and "scripts are not compiled" not in said:
            print(said, end="", file=sys.stderr)
            note("build failed", engine="compiled")
            return 2
        why = why or [l for l in said.splitlines() if "scripts are not compiled" in l]
        print(f"not compiled; {len(why)} reason(s):")
        for w in why:
            print("  " + w)
        note("refused", why=why)
        return 3
    a, a_ms = run("quickjs", quickjs)
    if len(set(a)) > 1:
        print("compare: QuickJS alone does not say the same thing each time, so there is nothing to "
              "compare with. Leave the changing lines out with --ignore REGEX.")
        note("not repeatable")
        return 2
    b, b_ms = run("compiled", compiled)
    odd = next((x for x in b if x != a[0]), None)
    differs = [] if odd is None else [n for n, x, y in zip(NAMES, a[0], odd) if x != y]
    result = " and ".join(differs) or "same"
    note(result, quickjs_ms=round(a_ms, 2), compiled_ms=round(b_ms, 2), runs=opt.runs,
         ignored=len(ignored))
    if odd is not None:
        if len(set(b)) > 1:
            print("The compiled program does not say the same thing each time; QuickJS does.")
        for n, x, y in zip(NAMES, a[0], odd):
            if x != y:
                x, y, where = first_difference(x, y)
                print(f"== {n} differs{where}")
                show("QuickJS", x)
                show("compiled", y)
    print(f"{result}: QuickJS {a_ms:.1f} ms, compiled {b_ms:.1f} ms (whole program, best run)")
    return 1 if differs else 0


try:
    status = main()
except subprocess.TimeoutExpired:
    print(f"compare: a run took over {opt.timeout} s (--timeout)", file=sys.stderr)
    note("timeout")
    status = 2
finally:
    if not opt.keep:
        shutil.rmtree(work, ignore_errors=True)
if log:
    print(f"records added to {log}", file=sys.stderr)
sys.exit(status)
