# todo: the end-to-end scripting demo

A small TODO app page rendered by Veneer, with both script languages on
one live page (SCRIPTING.md rule 1 and decision 4):

| File | Language | Does |
|---|---|---|
| `index.html` | HTML + `<style>` | the page: flexbox layout, theme colours in custom properties (`body.dark` swaps them), `:hover` on items and buttons (live's hover state), solid/dashed/dotted/double borders, a progress bar, `line-through` on done items, `::after` check marks |
| `app.js` | JavaScript (classic) | renders the list from an array; `+ Add` cycles through sample tasks (the subset renders no text inputs); a click on an item toggles `done` (one delegated listener on the list: `closest('li.item')`, `classList.toggle`); `Clear done` drops done items; the "N tasks left" counter; a `setTimeout` "Saved ✓" flash; `console.log` after each action |
| `Stats.dados` | DadoScript | a click listener on the **document** (`dom.add_listener`) that recomputes "x of y done" and the bar's width (`dom.set_style_property`). It runs after app.js's listeners in the same dispatch, so it always sees the updated list: DOM events reach listeners from both languages |
| `Theme.dados` | DadoScript | `dom.on_click` on `#theme` toggles `dark` on `<body>` |
| `dados_registry.dado` | Dado (generated) | maps `src="Stats.dados"` / `"Theme.dados"` to the compiled classes |
| `main.dado` | Dado | the host: text system per OS, raylib backend, JS + DadoScript runtimes, `live.open_file`, the frame loop, the scripted session |

Regenerate the registry after adding or renaming a `.dados` file:

```
python3 script/dados/gen/gen_registry.py -o examples/todo/dados_registry.dado \
    examples/todo/Stats.dados examples/todo/Theme.dados
```

## Running

From Veneer's directory (README.md, Building); `DADO_CFLAGS` and
`DADO_LDFLAGS` add `-I`/`-L` when raylib is not where the C compiler looks:

```
dado run examples/todo                                   # interactive window (480x720)
dado run examples/todo -- --session /tmp/todo            # scripted, headless
dado run examples/todo -- path/to/index.html --session /tmp/todo
```

The interactive mode needs a raylib with a window (with raylib's memory
platform, `-D RAYLIB_PLATFORM=memory`, there is none to look at; use
`--session`). Click items, `+ Add`, `Clear done` and `Dark`/`Light`; the final DOM is printed on exit.

## The scripted session

`--session out_dir` drives the page with simulated time: one `live.frame`
per 16 ms, no real clock, so the run is the same every time. Each click is
aimed at the centre of the element's border box, read from the page's own
layout (`element_rect` in main.dado: the DOM node's lexbor node is found in
the styletree, and that node's fragments in `layout.fragments_of_node`).
A click is pointer move, down and up, one frame each, and live's hit-testing
picks the target.

| PNG | Step | Should show |
|---|---|---|
| `step-01-initial.png` | page as opened | light theme; card "Today" with a dotted `Dark` button; "2 tasks left"; 3 items, "Water the basil" checked (orange box with ✓, struck through, grey); bar at 33%; "1 of 3 done"; no "Saved ✓" |
| `step-02-add.png` | click `+ Add` | 4 items ("Reply to Sam" added); "3 tasks left"; "1 of 4 done", bar 25%; "Saved ✓" in green; `+ Add` hovered (dark border) |
| `step-03-add.png` | click `+ Add` | 5 items ("Fix the bike light"); "4 tasks left"; "1 of 5 done", bar 20%; flash on |
| `step-04-add.png` | click `+ Add` | 6 items ("Book the dentist"); "5 tasks left"; "1 of 6 done", bar ~16%; flash on |
| `step-05-toggle-second.png` | click item 2 | "Buy oat milk" checked and struck through, its row hovered (beige); "4 tasks left"; "2 of 6 done", bar 33% |
| `step-06-hover.png` | hover item 4 | "Reply to Sam" row hovered; "Buy oat milk" no longer hovered |
| `step-07-theme-dark.png` | click `Dark` | dark theme everywhere (near-black page, dark card, light text, amber accents); the button reads `Light` |
| `step-08-clear-done.png` | click `Clear done` | dark; 4 open items, none checked; "4 tasks left"; "0 of 4 done", bar empty; "Saved ✓" on |
| `step-09-flash-gone.png` | wait 1.2 s | as 08 without "Saved ✓" |

Then the program prints checks (`#count`, `#stats`, `#theme` texts, 4 items,
`body.dark`, flash hidden, `#bar` width `0%`), each `ok` or `FAIL`, and the
final DOM serialization, and exits 0 when every check passed. Along the way
it prints the page's diagnostics (app.js's `console.log`s arrive as JS0101
notes) and what the DadoScript classes printed (`Stats: 1 of 4 done (25%),
update 2`, `Theme: dark`).
