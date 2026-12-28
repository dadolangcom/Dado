#!/usr/bin/env python3
"""Compiles every DadoGL snippet of docs/dadogl.md and docs/dadogl-for-glsl.md.

    python3 docs/dadogl_docs_test.py --dadoc <dadoc> [-v]

Run from anywhere; the tree is the directory above this file. It fails when a
snippet that should compile does not, and when one marked as refused compiles.

In dadogl.md, ```dado``` and ```dadogl``` fences carry `file=dir/name`; files of one
`dir` make one package. A `.dadogl` fence may carry `profiles=a,b` and
`error="text"`. A fence with no `file=` is a fragment shown for reading; only
the guide's one `set` line is of that kind, and it is also in the first program.

In dadogl-for-glsl.md each table row after `<!-- ctx: X -->` is compiled: the
backtick spans of its second cell are the lines of code, and the third cell is
same, spelled, GL only or no.

Where glslangValidator and naga are on PATH, the GLSL and WGSL are validated too.
"""
import argparse, os, re, shutil, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
TREE = os.path.dirname(HERE)
ALL = ["glsl330", "essl300", "wgsl", "msl23"]
GL = ["glsl330", "essl300"]
OTHER = ["wgsl", "msl23"]

PRELUDE = """package p

import "core:math"
import "core:linalg"
{head}
type In:
    [2]f32 pos
{extra}@vertex []In verts

type V:
    @position [4]f32 position
    [2]f32 uv
    [3]f32 normal
{member}
type Light: ([3]f32 dir, f32 power)
[4,4]f32 mvp
texture2 tex
sampler(linear, repeat) smp
{top}
"""
BODY = """    f32 a = v.uv.x
    f32 b = v.uv.y
    i32 k = i32(a * 10.0)
    i32 j = i32(b * 10.0)
    u32 u = u32(k)
    bool p = a > 0.5
    bool q = b > 0.5
    [2]f32 v2 = v.uv
    [3]f32 v3 = v.normal
    [4]f32 v4 = [a, b, a, b]
    [3,3]f32 m3 = [[a, 0.0, 0.0], [0.0, b, 0.0], [0.0, 0.0, 1.0]]
"""


def indent(lines):
    return "".join("    " + l + "\n" for l in lines)


def unit(ctx, code):
    """The `.dadogl` file that holds one row."""
    member, top, vert, frag, extra, head = "", [], [], [], "", ""
    fsig, ret, out = "[4]f32 fragment(V v):", "    return [a, b, 0.0, 1.0]\n", ""
    if ctx == "top":
        top = list(code)
        # A function nobody calls is not compiled: call the ones that take nothing.
        for l in code:
            m = re.match(r"\[4\]f32 (\w+)\(\):", l)
            if m:
                frag.append(f"v4 = {m[1]}()")
            m = re.match(r"void (bump)\(\):", l)
            if m:
                frag.append(f"{m[1]}()")
            m = re.match(r"\[4\]f32 (get)\(texture2", l)
            if m:
                frag.append(f"v4 = {m[1]}(tex, v2)")
            m = re.match(r"i32 (down)\(i32", l)
            if m:
                frag.append(f"k = {m[1]}(3)")
            m = re.match(r"f32 (use_it)\(\):", l)
            if m:
                frag.append(f"a = {m[1]}()")
    elif ctx == "unit":
        name = code[0].split()[-1]
        top = list(code)
        frag = [f"a += {name}[0]" if code[0].startswith("[8]") else f"a += {name}[0][0]"]
    elif ctx == "frag":
        frag = list(code)
    elif ctx == "vert":
        vert = list(code)
    elif ctx == "member":
        member = indent(code)
    elif ctx == "in":
        extra = indent(code)
    elif ctx == "head":
        head = "\n".join(code)
    elif ctx == "out":
        fsig = "F fragment(V v):"
        top = ["type F:"] + ["    " + l for l in code]
        ret = "    F o\n    return o\n"
    else:
        raise SystemExit(f"unknown context {ctx}")
    src = PRELUDE.format(member=member, top="\n".join(top), extra=extra, head=head)
    src += "\nV vertex(In i):\n    f32 a = i.pos.x\n    f32 b = i.pos.y\n    [2]f32 v2 = i.pos\n"
    src += "    [3]f32 v3 = i.pos ++ f32(0.0)\n    [4]f32 v4 = v3 ++ f32(1.0)\n" + indent(vert)
    if not any(l.startswith("return ") for l in vert):
        src += "    V o\n    o.position = v4\n    return o\n"
    src += f"\n{fsig}\n" + BODY + indent(frag) + ret
    return src


class Compiler:
    def __init__(self, dadoc):
        self.dadoc = os.path.abspath(dadoc)
        self.glslang = shutil.which("glslangValidator")
        self.naga = shutil.which("naga")

    def run(self, cwd, args):
        cmd = [self.dadoc, f"--collections={TREE}/collections", "--warnings=count", *args]
        r = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, timeout=300)
        return r.returncode, r.stdout + r.stderr

    def shader(self, path, profiles):
        """(ok, what was said) for one `.dadogl` file."""
        with tempfile.TemporaryDirectory() as out:
            # Two profiles at least, so that each file is named for its profile.
            asked = profiles if len(profiles) > 1 else profiles * 1 + ["glsl430" if profiles != ["glsl430"] else "wgsl"]
            code, said = self.run(os.path.dirname(path), [f"--experimental-shader={','.join(asked)}", "-o", f"{out}/o", path])
            if code:
                return False, said
            for f in os.listdir(out):
                p = f"{out}/{f}"
                if self.glslang and f.endswith((".frag", ".vert", ".comp")):
                    r = subprocess.run([self.glslang, p], capture_output=True, text=True)
                    if r.returncode:
                        return False, f"glslang refuses {f}: {r.stdout[:600]}"
                if self.naga and f == "o.wgsl":
                    shutil.copy(p, f"{out}/check.wgsl")
                    r = subprocess.run([self.naga, f"{out}/check.wgsl"], capture_output=True, text=True)
                    if r.returncode:
                        return False, f"naga refuses the WGSL: {r.stderr[:600]}"
            return True, said


def rows(path):
    ctx = None
    for n, line in enumerate(open(path), 1):
        m = re.match(r"<!-- ctx: (\w+) -->", line)
        if m:
            ctx = m[1]
            continue
        if not line.startswith("|"):
            ctx = None if line.strip() else ctx
            continue
        if not ctx:
            continue
        cells = [c.strip() for c in re.split(r"(?<!\\)\|", line.strip())[1:-1]]
        if len(cells) != 3 or cells[0] in ("GLSL", "---") or set(cells[0]) <= set("-"):
            continue
        code = [s.replace("\\|", "|") for s in re.findall(r"`([^`]*)`", cells[1])]
        yield n, ctx, cells[0], code, cells[2]


def row_job(cc, work, row):
    n, ctx, glsl, code, status = row
    d = f"{work}/row{n}"
    os.makedirs(d)
    path = f"{d}/P.dadogl"
    open(path, "w").write(unit(ctx, code))
    where = f"dadogl-for-glsl.md:{n}: {glsl}"
    if not code:
        return f"{where}: no code"
    if status in ("same", "spelled"):
        ok, said = cc.shader(path, ALL)
        return None if ok else f"{where}: should compile\n{said[:1200]}"
    if status == "GL only":
        ok, said = cc.shader(path, GL)
        if not ok:
            return f"{where}: should compile for GL\n{said[:1200]}"
        for p in OTHER:
            ok, said = cc.shader(path, [p, "msl23_subgroups" if p == "msl23" else "wgsl_subgroups"])
            if ok:
                return f"{where}: marked GL only, but {p} compiles"
        return None
    if status == "no":
        ok, said = cc.shader(path, ALL)
        if ok:
            return f"{where}: marked as refused, but compiles"
        if "internal error" in said or "error[" not in said:
            return f"{where}: the compiler failed instead of refusing\n{said[:600]}"
        if cc.verbose:
            first = [l for l in said.splitlines() if "error" in l][:1]
            print(f"refused {n}: {first}")
        return None
    return f"{where}: unknown status {status!r}"


def guide(cc, work):
    text = open(f"{HERE}/dadogl.md").read()
    fences = re.findall(r"^```(dado|dadogl) (file=[^\n]*)\n(.*?)^```$", text, re.M | re.S)
    packages, meta = {}, {}
    for _, info, body in fences:
        name = re.search(r"file=(\S+)", info)[1]
        d, f = name.rsplit("/", 1)
        os.makedirs(f"{work}/{d}", exist_ok=True)
        open(f"{work}/{d}/{f}", "w").write(body)
        packages.setdefault(d, []).append(f)
        prof = re.search(r"profiles=(\S+)", info)
        err = re.search(r'error="([^"]*)"', info)
        meta[name] = (prof[1].split(",") if prof else None, err[1] if err else None)
    bad = []
    for d, files in packages.items():
        for f in files:
            if not f.endswith(".dadogl"):
                continue
            profiles, error = meta[f"{d}/{f}"]
            # A file with no stage is a library: the shaders and programs that use it compile it.
            if not re.search(r"\b(vertex|fragment)\(|@compute", open(f"{work}/{d}/{f}").read()):
                continue
            ok, said = cc.shader(f"{work}/{d}/{f}", profiles or ALL)
            if error is None and not ok:
                bad.append(f"dadogl.md {d}/{f}: should compile\n{said[:1500]}")
            if error is not None and (ok or error not in said):
                bad.append(f"dadogl.md {d}/{f}: should be refused with {error!r}\n{said[:900]}")
        if "main.dado" in files:
            # The adapters are GL; the C is written, not linked.
            code, said = cc.run(f"{work}/{d}", ["--experimental-shader=glsl330", "-o", f"{work}/{d}.c", "."])
            if code:
                bad.append(f"dadogl.md {d}/main.dado: should compile\n{said[:1500]}")
        elif "/" not in d and not any(f.endswith(".dadogl") for f in files):
            bad.append(f"dadogl.md {d}: nothing compiles these files")
    return len(fences), bad


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dadoc", default=os.environ.get("DADO_DADOC", "dadoc"))
    ap.add_argument("-v", action="store_true")
    args = ap.parse_args()
    cc = Compiler(shutil.which(args.dadoc) or args.dadoc)
    cc.verbose = args.v
    with tempfile.TemporaryDirectory() as work:
        os.makedirs(f"{work}/g")
        n_guide, bad = guide(cc, f"{work}/g")
        table = list(rows(f"{HERE}/dadogl-for-glsl.md"))
        with ThreadPoolExecutor(2) as pool:
            bad += [r for r in pool.map(lambda r: row_job(cc, work, r), table) if r]
    for b in bad:
        print("FAIL", b)
    off = [n for n, p in (("glslangValidator", cc.glslang), ("naga", cc.naga)) if not p]
    if off:
        print("not validated, not on PATH:", ", ".join(off))
    print(f"docs: {n_guide} guide files, {len(table)} cheatsheet rows, {len(bad)} failures")
    sys.exit(1 if bad or not table or not n_guide else 0)


if __name__ == "__main__":
    main()
