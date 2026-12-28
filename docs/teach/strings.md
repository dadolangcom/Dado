# Text
Read this before you build, compare or convert strings.

There is no string type. Text is a run of bytes (UTF-8): `[]const char8` views it, `ref []char8` owns it, `[N]char8` holds it in place. A literal is a view that lasts the whole run.

```dado
void basics():
    []const char8 s = "héllo"
    fmt.println(#len(s))          // 6: bytes, not letters
    char8 first = s[0]            // a byte
    []const char8 cut = s[0..<2]  // cuts é in half
    fmt.println(first, cut == "h", s == "héllo")   // == compares content
    switch s:
        case "quit":
            pass
        else:
            pass
```

For code points use `core:chars`.

**No `+`.** `#format` joins and converts, with no format verbs: it writes each argument in order. `#format`, `strings.concat`, `join`, `replace`, `to_upper` and `split` make **new** storage that you own.

```dado
void build():
    ref []char8 a = #format("n=", 42, " ok=", true)
    defer #delete(a)
    ref [][]const char8 parts = strings.split("a,b", ",")
    defer #delete(parts)           // the list; its pieces view the input
    []const char8 t = strings.trim("  x  ")    // a view, nothing to free
    fmt.println(a, parts, t)
```

Lending an owner as text is just binding it: `[]const char8 view = a`. There is no conversion call.

**In a loop, build in one buffer**:

```dado
void lines():
    strings.Builder b = strings.builder()
    defer #delete(b)
    for i in 0..<3:
        strings.append(&b, "line;")
    fmt.println(strings.text(b))   // a view, good until the next append
```

**Text to numbers** fails rather than guesses:

```dado
i64 number():
    try i64 n = parse.to_i64("12") else:
        return 0
    return n
```

**A whole file, word by word.** `strings.line` takes a line the same way. Their `found` means "text follows", so it is false on the LAST word: test `#len(word)`.

```dado
import "core:os/fs"

i32 count_words([]const char8 path):
    try ref []char8 text = fs.read_file(path) else:
        return -1
    defer #delete(text)
    i32 n = 0
    []const char8 rest = text
    for #len(rest) > 0:
        ([]const char8 word, []const char8 more, bool _) = strings.field(rest)
        rest = more
        if #len(word) > 0: n += 1
    return n
```

A map keyed by text keeps its own copy of the key.

To C, see `dado agent c`: a view is not a `cstring`.
