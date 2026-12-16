<!-- dadoc 1.0.0-rc.10.3 -->
<!-- self-hosted (tools/dadoc) -->
# vendor:veneer/examples/dashboard/shared

package dashboard_shared — what the dashboard's hosts have in common,
whichever backend paints: the command line, the app's state (the page, the
JavaScript runtime, app.css as an author sheet), opening the page and
printing its diagnostics, and the backend-independent half of the forms
host (window focus, submissions and validation reports). The raylib host
is examples/dashboard (main.dado), the sokol one examples/dashboard_sokol;
each adds its own window, input, clipboard and cursor.

Veneer loads no `<link rel=stylesheet>` (SUBSET.md, HTML), so the host
reads `app.css` from the page's directory and passes it as an author sheet
(`style.Options.author_sheets`), which is where a browser would apply the
`<link>`. The `<link>` itself still gets its HTM0107 warning.

## Declarations

16 declarations, 15 public.

* `const []const char8 DEFAULT_PAGE = "examples/dashboard/index.html"`
* `const []const char8 SHEET = "app.css"`
* `const i32 WIDTH = 1440` — The viewport (CSS px) the window opens at, and of the session.
* `const i32 HEIGHT = 900`
* `type Args` — The command line: `[page.html] [-v] [--lodpi] [--session out_dir]`.
* `bool parse_args([]const []const char8 args, bool allow_session, []const char8 usage, ^Args out)` — Parses `args` (args[0] is the program) into `out`; `--session` only when…
* `type App` — The app's state. Made in place (`init`) and never moved: the runtimes…
* `void init(^App a, []const char8 page_path, bool verbose, bool hidpi)` — Sets up `a` in place for `page_path`: options, paint scratch, the…
* `void close(^App a)` — Closes the page and frees what `init` made.
* `bool open_page(^App a, ^text.TextSystem ts, []const char8 page_path, i32 w, i32 h)` — Opens the page at a `w` × `h` CSS px viewport and prints its diagnostics;…
* `void drain(^App a)` — Script diagnostics (JS console output included) that arrived since the…
* `diag.Severity least(^App a)` — The least severe diagnostic printed: everything with -v, else warnings.
* `void focus(^App a, bool focused)` — The window's focus changed: the caret stops blinking, `change` fires on…
* `void report_forms(^live.Page p, bool verbose)` — The page's submissions and validation reports since the last call…
* `void print_final_dom(^App a)` — The final DOM, printed when the window closes with -v.
