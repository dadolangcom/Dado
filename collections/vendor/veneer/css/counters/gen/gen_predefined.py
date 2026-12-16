#!/usr/bin/env python3
"""Generate css/counters/predefined.dado: every predefined counter style of
CSS Counter Styles Level 3 (§6 simple, §7 complex), as calls that fill a
`Registry` in the same descriptor model an `@counter-style` rule fills.

Run:  python3 -I css/counters/gen/gen_predefined.py

The data below is transcribed from the spec's own @counter-style blocks
(https://drafts.csswg.org/css-counter-styles-3/ §6, §7), as code points, so
nothing depends on how this file's editor handles CJK, Armenian or Hebrew.

§7's Japanese and Korean styles are defined by the spec as additive styles
(their additive-symbols tables are generated here from digit and marker
tables, exactly as the spec lists them); the four Chinese styles and
ethiopic-numeric need algorithms the descriptors cannot express, so they get
`System.Chinese` / `System.Ethiopic` and the algorithms live in generate.dado.
"""
import os

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.normpath(os.path.join(HERE, "..", "predefined.dado"))


def cps(*codes):
    return "".join(chr(c) for c in codes)


def run(first, n):
    return [chr(first + i) for i in range(n)]


def digits(first):
    return run(first, 10)


# Descriptor bits (must match model.dado's D_* constants).
D_SYSTEM, D_SYMBOLS, D_ADDITIVE, D_NEGATIVE, D_PREFIX, D_SUFFIX, D_RANGE, D_PAD, D_FALLBACK, D_SPEAK = (
    1, 2, 4, 8, 16, 32, 64, 128, 256, 512)

INF = None  # "infinite"

STYLES = []  # dicts, in id order


def style(name, system, symbols=None, additive=None, extends=None, first=1, negative=None,
          prefix=None, suffix=None, rng=None, pad=None, fallback=None, complex_=0):
    STYLES.append(dict(name=name, system=system, symbols=symbols or [], additive=additive or [],
                       extends=extends or "", first=first, negative=negative, prefix=prefix,
                       suffix=suffix, rng=rng, pad=pad, fallback=fallback, complex=complex_))


CJK_SUFFIX = "、"

# --- the six names an author may not override come first (ids 0..5) -------
style("decimal", "Numeric", symbols=list("0123456789"))
style("disc", "Cyclic", symbols=["•"], suffix=" ")
style("circle", "Cyclic", symbols=["◦"], suffix=" ")
style("square", "Cyclic", symbols=["▪"], suffix=" ")
# §6.3: the spec leaves the exact glyphs to the UA and suggests these (ltr).
style("disclosure-open", "Cyclic", symbols=["▾"], suffix=" ")
style("disclosure-closed", "Cyclic", symbols=["▸"], suffix=" ")

# --- §6.1 numeric ---------------------------------------------------------
style("decimal-leading-zero", "Extends", extends="decimal", pad=(2, "0"))
style("arabic-indic", "Numeric", symbols=digits(0x660))


def armenian_table(base):
    # weights 1..9, 10..90, 100..900, 1000..9000 → base .. base+35
    out = []
    i = 35
    for mag in (1000, 100, 10, 1):
        for d in range(9, 0, -1):
            out.append((d * mag, chr(base + (i))))
            i -= 1
    # i walked 35 → 0 in the order 9000..1
    return out


style("armenian", "Additive", additive=armenian_table(0x531), rng=[(1, 9999)])
style("upper-armenian", "Extends", extends="armenian")
style("lower-armenian", "Additive", additive=armenian_table(0x561), rng=[(1, 9999)])
style("bengali", "Numeric", symbols=digits(0x9E6))
style("cambodian", "Numeric", symbols=digits(0x17E0))
style("khmer", "Extends", extends="cambodian")
CJK_DIGITS = [chr(c) for c in (0x3007, 0x4E00, 0x4E8C, 0x4E09, 0x56DB, 0x4E94, 0x516D, 0x4E03, 0x516B, 0x4E5D)]
style("cjk-decimal", "Numeric", symbols=CJK_DIGITS, suffix=CJK_SUFFIX, rng=[(0, INF)])
style("devanagari", "Numeric", symbols=digits(0x966))
GEORGIAN = [(10000, 0x10F5), (9000, 0x10F0), (8000, 0x10EF), (7000, 0x10F4), (6000, 0x10EE),
            (5000, 0x10ED), (4000, 0x10EC), (3000, 0x10EB), (2000, 0x10EA), (1000, 0x10E9),
            (900, 0x10E8), (800, 0x10E7), (700, 0x10E6), (600, 0x10E5), (500, 0x10E4),
            (400, 0x10F3), (300, 0x10E2), (200, 0x10E1), (100, 0x10E0), (90, 0x10DF),
            (80, 0x10DE), (70, 0x10DD), (60, 0x10F2), (50, 0x10DC), (40, 0x10DB),
            (30, 0x10DA), (20, 0x10D9), (10, 0x10D8), (9, 0x10D7), (8, 0x10F1), (7, 0x10D6),
            (6, 0x10D5), (5, 0x10D4), (4, 0x10D3), (3, 0x10D2), (2, 0x10D1), (1, 0x10D0)]
style("georgian", "Additive", additive=[(w, chr(c)) for w, c in GEORGIAN], rng=[(1, 19999)])
style("gujarati", "Numeric", symbols=digits(0xAE6))
style("gurmukhi", "Numeric", symbols=digits(0xA66))
G = 0x5F3  # geresh
HEBREW = [(10000, cps(0x5D9, G)), (9000, cps(0x5D8, G)), (8000, cps(0x5D7, G)), (7000, cps(0x5D6, G)),
          (6000, cps(0x5D5, G)), (5000, cps(0x5D4, G)), (4000, cps(0x5D3, G)), (3000, cps(0x5D2, G)),
          (2000, cps(0x5D1, G)), (1000, cps(0x5D0, G)), (400, cps(0x5EA)), (300, cps(0x5E9)),
          (200, cps(0x5E8)), (100, cps(0x5E7)), (90, cps(0x5E6)), (80, cps(0x5E4)), (70, cps(0x5E2)),
          (60, cps(0x5E1)), (50, cps(0x5E0)), (40, cps(0x5DE)), (30, cps(0x5DC)), (20, cps(0x5DB)),
          (19, cps(0x5D9, 0x5D8)), (18, cps(0x5D9, 0x5D7)), (17, cps(0x5D9, 0x5D6)),
          (16, cps(0x5D8, 0x5D6)), (15, cps(0x5D8, 0x5D5)), (10, cps(0x5D9)), (9, cps(0x5D8)),
          (8, cps(0x5D7)), (7, cps(0x5D6)), (6, cps(0x5D5)), (5, cps(0x5D4)), (4, cps(0x5D3)),
          (3, cps(0x5D2)), (2, cps(0x5D1)), (1, cps(0x5D0))]
style("hebrew", "Additive", additive=HEBREW, rng=[(1, 10999)])
style("kannada", "Numeric", symbols=digits(0xCE6))
style("lao", "Numeric", symbols=digits(0xED0))
style("malayalam", "Numeric", symbols=digits(0xD66))
style("mongolian", "Numeric", symbols=digits(0x1810))
style("myanmar", "Numeric", symbols=digits(0x1040))
style("oriya", "Numeric", symbols=digits(0xB66))
style("persian", "Numeric", symbols=digits(0x6F0))
ROMAN = [(1000, "m"), (900, "cm"), (500, "d"), (400, "cd"), (100, "c"), (90, "xc"), (50, "l"),
         (40, "xl"), (10, "x"), (9, "ix"), (5, "v"), (4, "iv"), (1, "i")]
style("lower-roman", "Additive", additive=ROMAN, rng=[(1, 3999)])
style("upper-roman", "Additive", additive=[(w, s.upper()) for w, s in ROMAN], rng=[(1, 3999)])
style("tamil", "Numeric", symbols=digits(0xBE6))
style("telugu", "Numeric", symbols=digits(0xC66))
style("thai", "Numeric", symbols=digits(0xE50))
style("tibetan", "Numeric", symbols=digits(0xF20))

# --- §6.2 alphabetic ------------------------------------------------------
style("lower-alpha", "Alphabetic", symbols=list("abcdefghijklmnopqrstuvwxyz"))
style("lower-latin", "Extends", extends="lower-alpha")
style("upper-alpha", "Alphabetic", symbols=list("ABCDEFGHIJKLMNOPQRSTUVWXYZ"))
style("upper-latin", "Extends", extends="upper-alpha")
style("lower-greek", "Alphabetic", symbols=[chr(c) for c in range(0x3B1, 0x3CA) if c != 0x3C2])
HIRAGANA = [0x3042, 0x3044, 0x3046, 0x3048, 0x304A, 0x304B, 0x304D, 0x304F, 0x3051, 0x3053, 0x3055,
            0x3057, 0x3059, 0x305B, 0x305D, 0x305F, 0x3061, 0x3064, 0x3066, 0x3068, 0x306A, 0x306B,
            0x306C, 0x306D, 0x306E, 0x306F, 0x3072, 0x3075, 0x3078, 0x307B, 0x307E, 0x307F, 0x3080,
            0x3081, 0x3082, 0x3084, 0x3086, 0x3088, 0x3089, 0x308A, 0x308B, 0x308C, 0x308D, 0x308F,
            0x3090, 0x3091, 0x3092, 0x3093]
IROHA = [0x3044, 0x308D, 0x306F, 0x306B, 0x307B, 0x3078, 0x3068, 0x3061, 0x308A, 0x306C, 0x308B,
         0x3092, 0x308F, 0x304B, 0x3088, 0x305F, 0x308C, 0x305D, 0x3064, 0x306D, 0x306A, 0x3089,
         0x3080, 0x3046, 0x3090, 0x306E, 0x304A, 0x304F, 0x3084, 0x307E, 0x3051, 0x3075, 0x3053,
         0x3048, 0x3066, 0x3042, 0x3055, 0x304D, 0x3086, 0x3081, 0x307F, 0x3057, 0x3091, 0x3072,
         0x3082, 0x305B, 0x3059]
assert len(HIRAGANA) == 48 and len(IROHA) == 47
style("hiragana", "Alphabetic", symbols=[chr(c) for c in HIRAGANA], suffix=CJK_SUFFIX)
style("hiragana-iroha", "Alphabetic", symbols=[chr(c) for c in IROHA], suffix=CJK_SUFFIX)
# Katakana is hiragana + 0x60, letter for letter (the spec's tables agree).
style("katakana", "Alphabetic", symbols=[chr(c + 0x60) for c in HIRAGANA], suffix=CJK_SUFFIX)
style("katakana-iroha", "Alphabetic", symbols=[chr(c + 0x60) for c in IROHA], suffix=CJK_SUFFIX)

# --- §6.4 fixed -----------------------------------------------------------
EARTHLY = [0x5B50, 0x4E11, 0x5BC5, 0x536F, 0x8FB0, 0x5DF3, 0x5348, 0x672A, 0x7533, 0x9149, 0x620C, 0x4EA5]
HEAVENLY = [0x7532, 0x4E59, 0x4E19, 0x4E01, 0x620A, 0x5DF1, 0x5E9A, 0x8F9B, 0x58EC, 0x7678]
style("cjk-earthly-branch", "Fixed", symbols=[chr(c) for c in EARTHLY], suffix=CJK_SUFFIX, fallback="cjk-decimal")
style("cjk-heavenly-stem", "Fixed", symbols=[chr(c) for c in HEAVENLY], suffix=CJK_SUFFIX, fallback="cjk-decimal")

# --- §7.1 longhand East Asian ---------------------------------------------


def cjk_additive(digit_chars, markers, drop_one):
    """additive-symbols for 9999..0 as the spec lists them: for each place
    (thousands, hundreds, tens) digits 9..1 followed by the place's marker,
    the digit 1 omitted when `drop_one`; then the ones digits 9..1; then 0."""
    out = []
    for place, marker in ((1000, markers[2]), (100, markers[1]), (10, markers[0])):
        for d in range(9, 0, -1):
            sym = marker if (d == 1 and drop_one) else digit_chars[d] + marker
            out.append((d * place, sym))
    for d in range(9, 0, -1):
        out.append((d, digit_chars[d]))
    out.append((0, digit_chars[0]))
    return out


def chars(*codes):
    return [chr(c) for c in codes]


JA_INFORMAL = chars(0x3007, 0x4E00, 0x4E8C, 0x4E09, 0x56DB, 0x4E94, 0x516D, 0x4E03, 0x516B, 0x4E5D)
JA_INFORMAL_M = chars(0x5341, 0x767E, 0x5343)
JA_FORMAL = chars(0x96F6, 0x58F1, 0x5F10, 0x53C2, 0x56DB, 0x4F0D, 0x516D, 0x4E03, 0x516B, 0x4E5D)
JA_FORMAL_M = chars(0x62FE, 0x767E, 0x9621)
KO_HANGUL = chars(0xC601, 0xC77C, 0xC774, 0xC0BC, 0xC0AC, 0xC624, 0xC721, 0xCE60, 0xD314, 0xAD6C)
KO_HANGUL_M = chars(0xC2ED, 0xBC31, 0xCC9C)
KO_HANJA_I = chars(0x96F6, 0x4E00, 0x4E8C, 0x4E09, 0x56DB, 0x4E94, 0x516D, 0x4E03, 0x516B, 0x4E5D)
KO_HANJA_I_M = chars(0x5341, 0x767E, 0x5343)
KO_HANJA_F = chars(0x96F6, 0x58F9, 0x8CB3, 0x53C3, 0x56DB, 0x4E94, 0x516D, 0x4E03, 0x516B, 0x4E5D)
KO_HANJA_F_M = chars(0x62FE, 0x767E, 0x4EDF)
JA_NEG = (cps(0x30DE, 0x30A4, 0x30CA, 0x30B9), "")
KO_NEG = (cps(0xB9C8, 0xC774, 0xB108, 0xC2A4) + " ", "")
CJK_RANGE = [(-9999, 9999)]

style("japanese-informal", "Additive", additive=cjk_additive(JA_INFORMAL, JA_INFORMAL_M, True),
      rng=CJK_RANGE, negative=JA_NEG, suffix=CJK_SUFFIX, fallback="cjk-decimal", complex_=4)
style("japanese-formal", "Additive", additive=cjk_additive(JA_FORMAL, JA_FORMAL_M, False),
      rng=CJK_RANGE, negative=JA_NEG, suffix=CJK_SUFFIX, fallback="cjk-decimal", complex_=4)
style("korean-hangul-formal", "Additive", additive=cjk_additive(KO_HANGUL, KO_HANGUL_M, False),
      rng=CJK_RANGE, negative=KO_NEG, suffix=", ", fallback="cjk-decimal", complex_=4)
style("korean-hanja-informal", "Additive", additive=cjk_additive(KO_HANJA_I, KO_HANJA_I_M, True),
      rng=CJK_RANGE, negative=KO_NEG, suffix=", ", fallback="cjk-decimal", complex_=4)
style("korean-hanja-formal", "Additive", additive=cjk_additive(KO_HANJA_F, KO_HANJA_F_M, False),
      rng=CJK_RANGE, negative=KO_NEG, suffix=", ", fallback="cjk-decimal", complex_=4)

# complex_=4 marks the §7 additive styles above: an `extends` of one with
# `range: auto` gets the complex styles' range, -9999..9999 (§3.6).
# Chinese: algorithmic (generate.dado). `complex` indexes CHINESE_TABLES there:
# 0 simp-informal, 1 simp-formal, 2 trad-informal, 3 trad-formal.
SIMP_NEG = (chr(0x8D1F), "")
TRAD_NEG = (chr(0x8CA0), "")
style("simp-chinese-informal", "Chinese", complex_=0, rng=CJK_RANGE, negative=SIMP_NEG,
      suffix=CJK_SUFFIX, fallback="cjk-decimal")
style("simp-chinese-formal", "Chinese", complex_=1, rng=CJK_RANGE, negative=SIMP_NEG,
      suffix=CJK_SUFFIX, fallback="cjk-decimal")
style("trad-chinese-informal", "Chinese", complex_=2, rng=CJK_RANGE, negative=TRAD_NEG,
      suffix=CJK_SUFFIX, fallback="cjk-decimal")
style("trad-chinese-formal", "Chinese", complex_=3, rng=CJK_RANGE, negative=TRAD_NEG,
      suffix=CJK_SUFFIX, fallback="cjk-decimal")

# §7.2
style("ethiopic-numeric", "Ethiopic", rng=[(1, INF)], suffix="/ ")

# ---------------------------------------------------------------------------

for s in STYLES:
    for sym in s["symbols"]:
        assert "|" not in sym and "=" not in sym and '"' not in sym and "\\" not in sym
    ws = [w for w, _ in s["additive"]]
    assert ws == sorted(ws, reverse=True) and len(set(ws)) == len(ws), s["name"]

NAMES = [s["name"] for s in STYLES]
assert len(set(NAMES)) == len(NAMES)


def lit(text):
    assert '"' not in text and "\\" not in text and "\n" not in text
    return '"' + text + '"'


def const_name(name):
    return name.upper().replace("-", "_")


def rng_text(r):
    parts = []
    for lo, hi in r:
        parts.append(("inf" if lo is INF else str(lo)) + " " + ("inf" if hi is INF else str(hi)))
    return ",".join(parts)


lines = []
w = lines.append
w("// GENERATED by css/counters/gen/gen_predefined.py: do not edit.")
w("//")
w("// The predefined counter styles of CSS Counter Styles 3 (§6, §7), in the")
w("// descriptor model an @counter-style rule fills (see `Registry.def`). The")
w("// style ids below are stable: an author rule overriding a predefined name")
w("// keeps its id.")
w("package counters")
w("")
for i, n in enumerate(NAMES):
    w("// Style id of the predefined `%s`." % n)
    w("const i32 %s = %d" % (const_name(n), i))
w("")
w("// How many predefined styles there are; their ids are 0 ..< PREDEFINED_COUNT.")
w("const i32 PREDEFINED_COUNT = %d" % len(NAMES))
w("")
w("// The predefined names, by id.")
w("const [%d]string8 PREDEFINED_NAMES = [" % len(NAMES))
for n in NAMES:
    w("    %s," % lit(n))
w("]")
w("")
w("// Fills a new registry with every predefined style, in id order.")
w("private void load_predefined(^Registry r):")
for s in STYLES:
    mask = 0
    mask |= D_SYSTEM
    if s["symbols"]:
        mask |= D_SYMBOLS
    if s["additive"]:
        mask |= D_ADDITIVE
    neg_pre, neg_post = ("-", "")
    if s["negative"] is not None:
        mask |= D_NEGATIVE
        neg_pre, neg_post = s["negative"]
    prefix = ""
    if s["prefix"] is not None:
        mask |= D_PREFIX
        prefix = s["prefix"]
    suffix = ". "
    if s["suffix"] is not None:
        mask |= D_SUFFIX
        suffix = s["suffix"]
    rng = ""
    if s["rng"] is not None:
        mask |= D_RANGE
        rng = rng_text(s["rng"])
    pad_n, pad_s = 0, ""
    if s["pad"] is not None:
        mask |= D_PAD
        pad_n, pad_s = s["pad"]
    fallback = "decimal"
    if s["fallback"] is not None:
        mask |= D_FALLBACK
        fallback = s["fallback"]
    syms = "|".join(s["symbols"])
    adds = "|".join("%d=%s" % (wt, sym) for wt, sym in s["additive"])
    args = [lit(s["name"]), "System." + s["system"], lit(syms), lit(adds), lit(s["extends"]),
            str(s["first"]), lit(neg_pre), lit(neg_post), lit(prefix), lit(suffix), lit(rng),
            str(pad_n), lit(pad_s), lit(fallback), str(s["complex"]), str(mask)]
    w("    r.def(" + ", ".join(args) + ")")
w("")

with open(OUT, "w", encoding="utf-8") as f:
    f.write("\n".join(lines))
print("wrote", OUT, len(NAMES), "styles")
