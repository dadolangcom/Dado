<!-- dadoc 1.0.0-rc.10.3 -->
<!-- self-hosted (tools/dadoc) -->
# vendor:veneer/examples/dashboard

dashboard: Fernhill Ops, a fictitious operations dashboard (overview,
mail with ~200 messages, composer, contacts, settings) written as an
ordinary web page (index.html + app.css + data.js + app.js) and run on a
live page (package live) with the JavaScript runtime, painted with the
raylib backend.

    dashboard [page.html] [-v] [--lodpi]       interactive window (1440×900)
    dashboard [page.html] --session out_dir    scripted session, headless

Veneer loads no `<link rel=stylesheet>` (SUBSET.md, HTML), so this host
reads `app.css` from the page's directory and passes it as an author sheet
(`style.Options.author_sheets`), which is where a browser would apply the
`<link>`. The `<link>` itself still gets its HTM0107 warning. That, the
command line, opening the page and the backend-independent half of the
forms host are shared with the sokol host (examples/dashboard_sokol) in
package dashboard_shared (examples/dashboard/shared).

The window prints only warnings and errors; -v adds the notes (JavaScript
console output arrives as JS0101 notes) and the final DOM when it closes.

--session runs a fixed list of input steps (clicks, hovers, typed text,
keys) against simulated time (one live.frame every 16 ms of it, no real
clock), aims each pointer event at the centre of an element's border box
taken from the page's own layout, writes out_dir/step-NN-*.png after each
step, checks the final state of the DOM and exits 0 when every check
passed. README.md lists the steps and what each PNG should show.

## Declarations

55 declarations, 4 public.

* `^live.ClipboardRef forms_host_clipboard()` — The clipboard to pass to `live.frame`.
* `void forms_host_init()` — Makes the clipboard reference (once, after the window is open).
* `void forms_host_after(^live.Page p, ^raylib_backend.InputState input, bool verbose)` — After `live.frame`: the cursor for the hovered element, and the page's…
* `i32 main(i32 argc, ^rawptr argv)`
