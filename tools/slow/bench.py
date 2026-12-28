#!/usr/bin/env python3
"""Times each program of tools/slow/bench on QuickJS with rung 1 on and off, and compiled.

    flock /tmp/vm-bench.lock tools/slow/bench.py [NAME...]

Best of 5 rounds inside one run of each program, in ms. Below 20% is noise.
"""
import os
import shutil
import subprocess
import sys

HERE = os.path.dirname(os.path.realpath(__file__))
ROOT = os.path.realpath(os.path.join(HERE, "..", ".."))
WORK = os.path.join(os.environ.get("DADO_BUILD_DIR") or os.path.join(ROOT, "build", "slow"), "bench")
NAMES = {"first": ["fib(30)", "int loop", "objects+virtual", "strings"]}


def sh(args, cwd=None, env=None):
    done = subprocess.run(args, cwd=cwd, env=env, capture_output=True, text=True)
    if done.returncode:
        sys.exit(f"{' '.join(args)}\n{done.stdout[-3000:]}{done.stderr[-3000:]}")
    return done.stdout


def best(binary, cwd):
    """The rows' best times, and every other line the program printed (its answers)."""
    rows, said = [], []
    for line in sh([binary], cwd=cwd).splitlines():
        if line.startswith("R "):
            answer, us = line.split(" us ")
            rows.append([int(t) / 1000 for t in us.split()])
            said.append(answer)
        else:
            said.append(line)
    return [min(column) for column in zip(*rows)], said


def cflags():
    """dadoc's own compiler flags (tools/dado/defaults)."""
    with open(os.path.join(ROOT, "tools", "dado", "defaults")) as f:
        for line in f:
            if line.startswith('CFLAGS_BASE="'):
                return line.split('"')[1].split()
    sys.exit("no CFLAGS_BASE in tools/dado/defaults")


def main():
    os.makedirs(WORK, exist_ok=True)
    env = dict(os.environ, DADO_BUILD_DIR=os.path.join(WORK, "cache"))
    dado = os.path.join(ROOT, "dado")
    slow = os.path.join(WORK, "slow")
    sh([dado, "build", HERE, "-o", slow], env=env)
    print(f"{'program':<20}{'QuickJS':>10}{'rung 1 off':>12}{'compiled':>10}")
    for name in sys.argv[1:] or sorted(os.listdir(os.path.join(HERE, "bench"))):
        d = os.path.join(WORK, name)
        shutil.rmtree(d, ignore_errors=True)
        src = os.path.join(d, "src", name)
        shutil.copytree(os.path.join(HERE, "bench", name), src)
        ours = os.path.join(d, "ours", name)
        shutil.copytree(src, ours)
        sh([dado, "build", name, "--release", "-o", os.path.join(d, "on")], cwd=os.path.join(d, "src"), env=env)
        sh([dado, "build", name, "--release", "--pass=lower.rung1=off", "-o", os.path.join(d, "off")],
           cwd=os.path.join(d, "src"), env=env)
        sh([slow, os.path.join(ROOT, "collections"), name, os.path.join(d, "out.c")], cwd=os.path.join(d, "ours"), env=env)
        sh(["gcc", *cflags(), "-O2", "-w", os.path.join(d, "out.c"), "-o", os.path.join(d, "compiled"), "-lm"])
        times, said = zip(*(best(os.path.join(d, b), d) for b in ("on", "off", "compiled")))
        if not said[0] == said[1] == said[2]:
            sys.exit(f"{name}: the three builds print different answers")
        for i, row in enumerate(NAMES.get(name, [name])):
            print(f"{row:<20}{times[0][i]:>10.1f}{times[1][i]:>12.1f}{times[2][i]:>10.1f}", flush=True)


main()
