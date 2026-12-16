<!-- dadoc 1.0.0-rc.10.3 -->
<!-- self-hosted (tools/dadoc) -->
# vendor:veneer/css/counters

Resolving `extends` and `fallback` (Counter Styles 3 §3.1.7, §3.5), and the
counter algorithms (§2 "generate a counter representation", §3.1, §7).

## Declarations

177 declarations, 125 public.

* `const i32 MAX_REPR = 60` — The longest representation (in code points, prefix and suffix excluded)
* `void finalize(^Registry r, ^diag.List diags)` — Resolves every style's `extends` chain and fallback into its `r_*` fields.
* `i32 resolve_name(^Registry r, []const char8 name, base.Span span, ^diag.List diags)` — The id of the counter style `name` names (normalised as §3.1 says), or…
* `ref []char8 format(^Registry r, i32 id, i64 value)` — The representation of `value` in style `id` (Counter Styles 3 §2 "generate…
* `ref []char8 format_name(^Registry r, []const char8 name, i64 value)` — `format` for a style named `name` (decimal when no style has that name;…
* `ref []char8 marker_text(^Registry r, i32 id, i64 value)` — The text of a `::marker` generated from `list-style-type: <counter-style>`
* `ref []char8 marker_string([]const char8 s)` — The marker text of `list-style-type: <string>`: the string itself (Lists 3…
* `ref []char8 counters_text(^Registry r, []i64 values, []const char8 sep, i32 id)` — `counters(name, sep, style)`: each value's representation (outermost…
* `void append_repr(^Registry r, ^ref []char8 out, i32 id, i64 value)` — Appends the representation of `value` in style `id` to `out` (see `format`).
* `bool in_range(^Registry r, i32 id, i64 v)` — Whether `v` is in style `id`'s range (§3.6): its `range` descriptor, or the…
* `const [4][]const char8 CHINESE_DIGITS = [ "零一二三四五六七八九", "零壹贰叁肆伍陆柒捌玖", "零一二三四五六七八九", "零壹貳參肆伍陸柒捌玖", ]` — §7.1.3 digits 0–9 of the Chinese styles (each 3 UTF-8 bytes):
* `const [4][]const char8 CHINESE_MARKERS = [ "十百千", "拾佰仟", "十百千", "拾佰仟", ]` — §7.1.3 digit markers for tens, hundreds, thousands (3 bytes each).
* `type Txt` — A run of text in a pool: (begin, len) bytes.
* `type Bounds` — One `range` entry: lower and upper bounds, inclusive. `infinite` is…
* `type AddSym` — One `additive-symbols` tuple: a weight and its symbol.
* `const i64 NEG_INF = -9223372036854775807 - 1` — The lowest i64: `infinite` as a lower bound.
* `const i64 POS_INF = 9223372036854775807` — The highest i64: `infinite` as an upper bound.
* `enum i32 System` — A counter style's `system` (Counter Styles 3 §3.1), plus the two…
* `enum i32 SpeakAs: (Auto, Bullets, Numbers, Words, SpellOut, Style)` — The `speak-as` descriptor (§3.10). `Style` means a counter style name in…
* `enum i32 SymbolsType: (Cyclic, Numeric, Alphabetic, Symbolic, Fixed)` — The `<symbols-type>` of a `symbols()` function (§5.1).
* `const u32 D_SYSTEM = 1` — Descriptor bits: which descriptors a style was given (`Style.given`). An…
* `const u32 D_SYMBOLS = 2`
* `const u32 D_ADDITIVE = 4`
* `const u32 D_NEGATIVE = 8`
* `const u32 D_PREFIX = 16`
* `const u32 D_SUFFIX = 32`
* `const u32 D_RANGE = 64`
* `const u32 D_PAD = 128`
* `const u32 D_FALLBACK = 256`
* `const u32 D_SPEAK = 512`
* `type Style` — One counter style: its descriptors as given (predefined data, an…
* `type Registry` — Every counter style of one document.
* `[]const char8 Registry.text(^self, Txt t)` — The pool text of `t`.
* `Txt Registry.intern(^self, []const char8 s)` — Copies `s` into the pool.
* `[]const char8 Registry.name_of(^self, i32 id)` — The name of style `id` ("" for an anonymous style).
* `i32 Registry.count(^self)` — How many styles the registry holds (ids are 0 ..< count).
* `i32 Registry.find_exact(^self, []const char8 name)` — The id of the style named exactly `name` (no normalisation), or -1.
* `i32 Registry.find(^self, []const char8 name)` — The id of the style called `name`, after the spec's normalisation…
* `i32 Registry.store(^self, ^const Style st)` — Adds `st` as a new style, or replaces the style of the same name (which…
* `void Registry.free(^self)` — Frees every array. Not needed under a document arena.
* `Registry registry()` — A new registry holding every predefined counter style, finalized.
* `Style blank_style()` — A style with every descriptor at its initial value (Counter Styles 3 §3):
* `ref []char8 normalize_name([]const char8 name)` — The spec's name normalisation (Counter Styles 3 §3.1): counter style names…
* `bool is_reserved_name([]const char8 name)` — Whether `name` (normalised) is one of the six names an author rule may not…
* `bool uses_negative(System s)` — Whether a system uses a negative sign (§3.1): symbolic, alphabetic,…
* `const i32 DECIMAL = 0` — Style id of the predefined `decimal`.
* `const i32 DISC = 1` — Style id of the predefined `disc`.
* `const i32 CIRCLE = 2` — Style id of the predefined `circle`.
* `const i32 SQUARE = 3` — Style id of the predefined `square`.
* `const i32 DISCLOSURE_OPEN = 4` — Style id of the predefined `disclosure-open`.
* `const i32 DISCLOSURE_CLOSED = 5` — Style id of the predefined `disclosure-closed`.
* `const i32 DECIMAL_LEADING_ZERO = 6` — Style id of the predefined `decimal-leading-zero`.
* `const i32 ARABIC_INDIC = 7` — Style id of the predefined `arabic-indic`.
* `const i32 ARMENIAN = 8` — Style id of the predefined `armenian`.
* `const i32 UPPER_ARMENIAN = 9` — Style id of the predefined `upper-armenian`.
* `const i32 LOWER_ARMENIAN = 10` — Style id of the predefined `lower-armenian`.
* `const i32 BENGALI = 11` — Style id of the predefined `bengali`.
* `const i32 CAMBODIAN = 12` — Style id of the predefined `cambodian`.
* `const i32 KHMER = 13` — Style id of the predefined `khmer`.
* `const i32 CJK_DECIMAL = 14` — Style id of the predefined `cjk-decimal`.
* `const i32 DEVANAGARI = 15` — Style id of the predefined `devanagari`.
* `const i32 GEORGIAN = 16` — Style id of the predefined `georgian`.
* `const i32 GUJARATI = 17` — Style id of the predefined `gujarati`.
* `const i32 GURMUKHI = 18` — Style id of the predefined `gurmukhi`.
* `const i32 HEBREW = 19` — Style id of the predefined `hebrew`.
* `const i32 KANNADA = 20` — Style id of the predefined `kannada`.
* `const i32 LAO = 21` — Style id of the predefined `lao`.
* `const i32 MALAYALAM = 22` — Style id of the predefined `malayalam`.
* `const i32 MONGOLIAN = 23` — Style id of the predefined `mongolian`.
* `const i32 MYANMAR = 24` — Style id of the predefined `myanmar`.
* `const i32 ORIYA = 25` — Style id of the predefined `oriya`.
* `const i32 PERSIAN = 26` — Style id of the predefined `persian`.
* `const i32 LOWER_ROMAN = 27` — Style id of the predefined `lower-roman`.
* `const i32 UPPER_ROMAN = 28` — Style id of the predefined `upper-roman`.
* `const i32 TAMIL = 29` — Style id of the predefined `tamil`.
* `const i32 TELUGU = 30` — Style id of the predefined `telugu`.
* `const i32 THAI = 31` — Style id of the predefined `thai`.
* `const i32 TIBETAN = 32` — Style id of the predefined `tibetan`.
* `const i32 LOWER_ALPHA = 33` — Style id of the predefined `lower-alpha`.
* `const i32 LOWER_LATIN = 34` — Style id of the predefined `lower-latin`.
* `const i32 UPPER_ALPHA = 35` — Style id of the predefined `upper-alpha`.
* `const i32 UPPER_LATIN = 36` — Style id of the predefined `upper-latin`.
* `const i32 LOWER_GREEK = 37` — Style id of the predefined `lower-greek`.
* `const i32 HIRAGANA = 38` — Style id of the predefined `hiragana`.
* `const i32 HIRAGANA_IROHA = 39` — Style id of the predefined `hiragana-iroha`.
* `const i32 KATAKANA = 40` — Style id of the predefined `katakana`.
* `const i32 KATAKANA_IROHA = 41` — Style id of the predefined `katakana-iroha`.
* `const i32 CJK_EARTHLY_BRANCH = 42` — Style id of the predefined `cjk-earthly-branch`.
* `const i32 CJK_HEAVENLY_STEM = 43` — Style id of the predefined `cjk-heavenly-stem`.
* `const i32 JAPANESE_INFORMAL = 44` — Style id of the predefined `japanese-informal`.
* `const i32 JAPANESE_FORMAL = 45` — Style id of the predefined `japanese-formal`.
* `const i32 KOREAN_HANGUL_FORMAL = 46` — Style id of the predefined `korean-hangul-formal`.
* `const i32 KOREAN_HANJA_INFORMAL = 47` — Style id of the predefined `korean-hanja-informal`.
* `const i32 KOREAN_HANJA_FORMAL = 48` — Style id of the predefined `korean-hanja-formal`.
* `const i32 SIMP_CHINESE_INFORMAL = 49` — Style id of the predefined `simp-chinese-informal`.
* `const i32 SIMP_CHINESE_FORMAL = 50` — Style id of the predefined `simp-chinese-formal`.
* `const i32 TRAD_CHINESE_INFORMAL = 51` — Style id of the predefined `trad-chinese-informal`.
* `const i32 TRAD_CHINESE_FORMAL = 52` — Style id of the predefined `trad-chinese-formal`.
* `const i32 ETHIOPIC_NUMERIC = 53` — Style id of the predefined `ethiopic-numeric`.
* `const i32 PREDEFINED_COUNT = 54` — How many predefined styles there are; their ids are 0 ..< PREDEFINED_COUNT.
* `const [54][]const char8 PREDEFINED_NAMES = [ "decimal", "disc", "circle", "square", "disclosure-open", "disclosure-closed", "decimal-leading-zero", "arabic-indic", "armenian", "upper-armenian", "lower-armenian", "bengali", "cambodian", "khmer", "cjk-decimal", "devanagari", "georgian", "gujarati", "gurmukhi", "hebrew", "kannada", "lao", "malayalam", "mongolian", "myanmar", "oriya", "persian", "lower-roman", "upper-roman", "tamil", "telugu", "thai", "tibetan", "lower-alpha", "lower-latin", "upper-alpha", "upper-latin", "lower-greek", "hiragana", "hiragana-iroha", "katakana", "katakana-iroha", "cjk-earthly-branch", "cjk-heavenly-stem", "japanese-informal", "japanese-formal", "korean-hangul-formal", "korean-hanja-informal", "korean-hanja-formal", "simp-chinese-informal", "simp-chinese-formal", "trad-chinese-informal", "trad-chinese-formal", "ethiopic-numeric", ]` — The predefined names, by id.
* `const [10][]const char8 DESCRIPTORS = [ "system", "symbols", "additive-symbols", "negative", "prefix", "suffix", "range", "pad", "fallback", "speak-as", ]` — The descriptor names of `@counter-style`, for "did you mean".
* `i32 register(^Registry r, ^syntax.Stylesheet s, i32 rule, ^diag.List diags)` — Processes one `@counter-style` rule (`rule` indexes `s.rules`; the caller…
* `[]const char8 system_name(System s)` — The keyword of a system, as written.
* `bool is_wide_keyword([]const char8 s)` — The CSS-wide keywords and `default`, which no <custom-ident> may be.
* `i32 add_symbols_style(^Registry r, SymbolsType t, []const []const char8 symbols)` — Adds the anonymous counter style of `symbols(<type> <symbols>)` (§5.1):
* `i32 parse_symbols_function(^Registry r, ^syntax.Stylesheet s, i32 fn, ^diag.List diags)` — Parses the `symbols()` function whose function token is `fn` and adds its…
* `type Instance` — One counter instance: a name, the depth of the element that created it,…
* `type Frame` — One entered element or pseudo-element.
* `type CounterScope` — The counter state of one walk over a document (see the file comment).
* `i32 CounterScope.name_id(^self, []const char8 name)` — The id of counter name `name` (interned on first use). Names are…
* `[]const char8 CounterScope.name_text(^self, i32 id)` — The text of name id `id`.
* `void CounterScope.start(^self)` — Begins a walk from the root. The initial values of `reversed()`
* `bool CounterScope.needs_second_walk(^self)` — After a walk: whether it used `reversed()` counters whose initial…
* `void CounterScope.enter(^self, bool list_item)` — Enters an element or pseudo-element that generates a box, as the next…
* `void CounterScope.reset(^self, []const char8 name, i64 value = 0, bool reversed = false, bool has_value = true)` — One `counter-reset` entry of the current element: `name value`, or…
* `void CounterScope.reset_reversed(^self, []const char8 name)` — `counter-reset: reversed(name)` with no value.
* `void CounterScope.increment(^self, []const char8 name, i64 by = 1)` — One `counter-increment` entry (`name by`). Entries add up.
* `void CounterScope.set(^self, []const char8 name, i64 value = 0)` — One `counter-set` entry (`name value`). The last one for a name wins.
* `i64 CounterScope.counter(^self, []const char8 name)` — `counter(name)` for the current element or pseudo-element: the…
* `ref []i64 CounterScope.counters(^self, []const char8 name)` — `counters(name, …)`: the values of every counter of that name in scope,…
* `bool CounterScope.list_item_reversed(^self)` — Whether the innermost `list-item` counter in scope is reversed (a…
* `void CounterScope.leave(^self)` — Leaves the current element: applies its operations if nothing did yet,…
* `CounterScope scope()` — A new counter walker; call `start` before the first `enter`.
* `i64 clamp32(i64 v)` — Counter values are clamped to the 32-bit range, as browsers do (CSS…
