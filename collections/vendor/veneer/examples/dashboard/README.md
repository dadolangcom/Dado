# dashboard: Fernhill Ops

A fictitious operations dashboard for a fictitious company (Fernhill Supply
Co.; every person, company and figure is invented), written as an ordinary web
page and run natively by Veneer with its JavaScript runtime. It is the
project's finish-line app: it exercises every basic control (text, email,
tel, url, password, search and number inputs, checkboxes, radios, switches,
range, select with optgroups, textarea, buttons, progress, meter, output,
fieldset/legend), real scrolling panes, menus, a modal dialog, toasts and
keyboard navigation, and is meant to look the same in Chrome and natively.

| File | Does |
|---|---|
| `index.html` | the shell: sidebar (views, mailboxes with counts, labels, profile), and five views — Overview, Mail, Compose, Contacts, Settings — plus the confirm dialog and the toast |
| `app.css` | all styles: custom properties for the palette, a 4/8 px spacing scale, flex layout with one grid (the Overview KPI cards: `grid-auto-flow: column` with equal `minmax(0, 1fr)` columns, pixel-identical to the flex version it replaced in Chrome 158), icons as inline SVG (`.ico`, stroked in currentColor), gradients (the brand mark, the first KPI card, the skeleton shimmer), Inter through `@font-face` (`fonts/`); motion only in the loading states (`@keyframes` spin / loadbar / shimmer, the toast's transitions, a `prefers-reduced-motion: reduce` block) |
| `data.js` | generated data: 200 messages, 36 contacts, KPIs per period, goals, capacity, tasks, activity. A seeded PRNG and a fixed "now" (Thu Dec 10 2026, 9:41) make every run identical |
| `img/dana.png` | the profile photo in the sidebar (an invented, drawn avatar): an `<img>` cropped round with `object-fit: cover` |
| `app.js` | the app, plain DOM: one IIFE, delegated listeners, no framework |
| `main.dado`, `forms_host.dado` | the native host: raylib window or the scripted `--session` |
| `../dashboard_sokol/main.dado` | the same window on the sokol backend (sokol_app + sokol_gfx): same page, command line (no `--session`) and behaviour; the viewport follows the window |
| `shared/` | package dashboard_shared, what both hosts share: command line, app.css as an author sheet, opening the page, diagnostics, window focus, form reports |

Open `index.html` in Chrome directly (`#mail`, `#compose`, `#contacts`,
`#settings` in the URL pick the first view).

## What it does

- **Overview**: KPI cards (period select switches the figures), a bar chart
  of divs with hover tooltips and a gridline scale, quarterly goals as
  `<progress>`, warehouse capacity as `<meter>` (low/high/optimum), a task
  list (add with Enter, validation for empty/duplicate, tick, delete with
  Undo, All/Open/Done filter, clear completed), an activity timeline
  (rendered with one `innerHTML`).
- **Insights** (the `<canvas>` 2D API): "Orders per hour", a line chart with
  a gradient-filled area, grid and labels drawn with `fillText`, revealed left
  to right by a `requestAnimationFrame` animation (a growing `clip()`), and a
  hover tooltip (pointermove hit-tests the nearest point by `offsetX`); a
  sketch pad (pointer events with `setPointerCapture` and `offsetX/Y`, five
  colours, three brush sizes, Undo and Clear from a stroke list, Export PNG
  through `toDataURL` into an `<img>` beside it). Both canvases are sized
  `devicePixelRatio` × their CSS size and drawn through `setTransform(dpr, …)`.
- **Mail**: mailboxes and labels with counts; a paged list (50 per page by
  default) with initials avatars, unread dot and bold, star, label tag,
  ellipsised snippet, relative dates; live search (all words must match
  sender, address, subject, preview or label); sort select; multi-select
  checkboxes with select-all (indeterminate), bulk Archive / Mark read /
  Mark unread / Star / Delete with Undo; reading pane with Archive, Delete,
  Mark unread, Star, a *Move to* menu (moves and labels; arrow keys, Escape),
  a context menu on each row (right-click: Open, Mark read/unread, Star,
  Archive, Delete; placed at the pointer's `clientX`/`clientY` and kept in
  the window, its items rendered with `innerHTML`),
  previous/next, and a quick reply form; drafts open in the composer.
- **Compose**: To (several addresses, validated), Cc (revealed on demand),
  Subject, a rich-text body (a `contenteditable` editor, FORMS.md) with a
  toolbar driving `document.execCommand` (bold, italic, underline, bulleted
  and numbered lists, clear formatting; Ctrl+B/I/U) whose buttons show their
  state (`queryCommandState`), a signature from Settings; the text and HTML
  go with the form in hidden inputs; word/character count, priority,
  read-receipt and copy checkboxes; Send (button or Ctrl+Enter) validates
  inline and shows a toast with Undo; Save draft; Discard asks first;
  leaving with changes autosaves a draft.
- **Contacts**: searchable directory with filter chips (all, favourites,
  internal, partners), a detail form (required fields, email and phone
  validation, notes counter), Save / Revert, favourite, "Send email" opens
  the composer.
- **Settings**: four tabs (Profile, Security, Notifications, Preferences) in
  one form; required fields and inline messages, tabs with errors are marked
  and the first error is focused; password show/hide and a strength meter;
  number spin boxes with ranges and steps; switches (checkbox + CSS); a range
  with a live `<output>`; radio cards; a sticky save bar that tracks unsaved
  changes; Reset discards them. Saving applies the name everywhere, the inbox
  density, page size, default sort, preview and avatar visibility, and the
  signature.
- **Loading states**: the data is local, but views load as if fetched
  (`load()`: a 640 ms timer). Meanwhile an indeterminate progress bar runs
  along the top (a fill sliding by `transform` keyframes inside an
  `overflow: hidden` bar), and skeletons stand where the content will be:
  grey blocks whose gradient highlight moves by `background-position`
  keyframes — KPI cards and chart bars (Overview, at start and on
  Refresh, whose icon turns), message rows (each mail folder the first
  time), contact cards (Contacts the first time). The Insights series
  loads under a ring spinner (`rotate` keyframes), first and on its
  Refresh. Toasts slide in and out with `transform` + `opacity`
  transitions; `transitionend` hides them. With `prefers-reduced-motion:
  reduce` spinners, bar and shimmer stand still and toasts fade in place.
  Every one of these animates a composited (transform, opacity) or
  paint-only (background-position) property: no restyle, no layout per
  frame.
- **Keyboard**: visible focus rings; `c` compose, `g` overview; in Mail `j`/`k`
  (or arrows) next/previous, `Enter` open, `x` select, `s` star, `e` archive,
  `#`/`Delete` trash, `u` unread, `/` search; `Escape` closes the dialog or
  menu, clears the search, leaves a field, then clears the selection.

Performance: the message list is a pool of row elements created once; a
filter, sort, page or state change rewrites only the text and classes that
changed (each row caches what it last wrote). Contacts are built once and
filtered by `hidden`. Overview parts render once; only the parts whose data
changed re-render.

## Running

From Veneer's directory (README.md, Building); `DADO_CFLAGS` and
`DADO_LDFLAGS` add `-I`/`-L` when raylib is not where the C compiler looks:

```
dado run examples/dashboard                              # window, 1440×900
dado run examples/dashboard -- --session /tmp/dash       # scripted, headless
dado run examples/dashboard_sokol                        # sokol window
```

Veneer loads no `<link rel=stylesheet>`, so the host (`shared/`) reads `app.css`
from the page's directory and passes it as an author sheet; the `<link>`
still gets its HTM0107 warning.

## The scripted session

`--session out_dir` drives the page with simulated time (one `live.frame` per
16 ms), clicking the centre of each target's border box, typing one ASCII
character per frame (`key_down` with the character as key and text) and
pressing named keys. Steps without a PNG name are intermediate inputs. Steps that open a view
for the first time wait until it has loaded; steps that show a toast
(10, 16, 18, 22, 25) wait 304 ms, until it has slid in.

| PNG | Step | Should show |
|---|---|---|
| `step-01-overview` | as opened, 760 ms (the figures load in 640) | Overview: "Good morning, Dana", four KPI cards, bar chart Thu–Wed (scale 0–300), goals bars, capacity meters (East Yard 94% red), tasks, activity |
| `step-02-chart-hover` | hover Friday's bar | Fri bar dark blue with a "198" tooltip above it |
| `step-03-task-added` | type "Call Ridgeway about pallets", Enter | the task first in the list, input empty, "2 of 7 done" |
| `step-04-task-done` | tick it | struck through, "3 of 7 done" |
| `step-05-mail` | sidebar Mail, 760 ms (the Inbox loads) | Inbox, "31 unread", 50 rows, "1–50 of 140", reading pane empty state |
| `step-06-open-message` | click row 2 | Quinn Gallo "Service visit confirmation" open (row tinted, no longer bold), Mail count 30 |
| `step-07-j-next` | `j` | row 3 open (Greta Fairbairn, "Peak staffing plan for Millbrook"), 29 |
| `step-08-s-star` | `s` | its star yellow, reading pane "★ Starred", Starred count 18 |
| `step-09-two-selected` | tick rows 3 and 4 | blue bulk bar "2 selected" with Archive … Delete |
| `step-10-archived` | Archive | rows gone, "1–50 of 138", the next message (Dev Fairbairn, 3:59 AM) open and read (28), toast "2 conversations archived · Undo" |
| `step-11-search` | type "invoice" in search | "10 found", only invoice rows |
| `step-12-search-cleared` | Escape | full list again |
| `step-13-move-menu` | Move to ▾ | menu with Inbox/Archive/Spam and four labels |
| `step-14-menu-closed` | Escape | menu closed |
| `step-15-compose` | New message | composer, focus in To |
| `step-16-compose-errors` | Send | red messages under To, Subject and body, toast "Check the highlighted fields" |
| `step-17-compose-filled` | type To/Subject/body, Ctrl+A, Bold | errors gone; the body's text bold and selected, the B tool on |
| `step-18-sent` | Ctrl+Enter | back in Mail, toast "Message sent to maya.okafor@fernhill.example · Undo" |
| `step-19-contact` | Contacts (760 ms: the directory loads), third contact | Ines Achterberg's form |
| `step-20-settings` | Settings | Profile tab |
| `step-21-prefs-compact` | Preferences, Compact | Compact radio card selected, "You have unsaved changes" |
| `step-22-saved` | Save changes | "All changes saved", toast "Settings saved" |
| `step-23-inbox-compact` | Inbox | denser rows (checkbox and star side by side, small avatars) |
| `step-24-discard-dialog` | New message, subject "Never mind", Discard | dimmed page, "Discard this message?" dialog |
| `step-25-discarded` | Discard | Mail, toast "Draft discarded" |
| `step-26-toast-gone` | wait 4.5 s | no toast |
| `step-27-row-menu` | right-click row 6 | the row's context menu at the pointer: Open, Mark as unread, Add star, Archive, Delete |
| `step-28-row-starred` | Add star | the menu closed, row 6's star yellow, Starred 19 |
| `step-29-insights-reveal` | sidebar Insights, 736 ms (the series loads under a spinner, then 112 ms of reveal) | "Orders per hour": grid and scale drawn, the line and its gradient area revealed up to about 12:00 (requestAnimationFrame), sketch pad empty |
| `step-30-insights` | wait 0.8 s | the whole series with its points, "Total 1,034 · peak 17:00" |
| `step-31-trend-hover` | hover the chart's centre | the 13:00 point larger with a dashed guide, tooltip "13:00–14:00 / 77 orders" |
| `step-32-sketch-stroke` | drag across the pad | a dark 5 px zig-zag stroke, "1 stroke", Undo and Clear enabled |
| `step-33-brush-changed` | red swatch, Bold, drag | a second stroke, red and 12 px, "2 strokes" |
| `step-34-undo` | Undo | the red stroke gone, "1 stroke" |
| `step-35-export` | Export PNG | the dark stroke shown in the `<img>` beside the pad (a `toDataURL` PNG), "Exported PNG · 520 × 240 px" |
| `step-36-refreshing` | Overview, Refresh, 320 ms | Refresh's icon turned 144°, the progress bar along the top, four skeleton KPI cards and seven grey bars mid-shimmer |
| `step-37-refreshing-later` | 12 frames, measured | the same 192 ms later; natively the frames are checked: no restyle, no layout, each frame's damage inside the icon, bar and skeletons |
| `step-38-toast-sliding` | 160 ms | the figures loaded, the toast "Figures refreshed at 9:41 AM" 48 ms into its slide (lower, translucent) |
| `step-39-refreshed` | 304 ms | the toast fully in, no progress bar |
| `step-40-archive-loading` | Archive, 320 ms | eight skeleton rows mid-shimmer under "Archive · 24 messages", the progress bar |
| `step-41-archive-loaded` | 400 ms | the Archive list |
| `step-42-chart-spinner` | Insights (912 ms), its Refresh (160 ms), 16 frames measured | a blank chart with the ring spinner and "Loading orders…", Refresh disabled, "Loading…"; natively: no restyle, no layout, damage only around the spinner |
| `step-43-chart-reloaded` | 1008 ms | the series revealed again, "Total 1,034 · peak 17:00" |
| `step-44-idle` | Inbox, 1600 ms | the toast slid out; natively nothing asks for a frame (`live.next_wakeup` = +∞) and a frame does nothing |

Then the checks (each `ok` or `FAIL`; exit 0 when all pass): `#task-count`
"3 of 7 done", the new task first, `#nav-unread` "28", 5 drafts, folder
"Inbox", pager "1–50 of 138", `#app.density-compact`, Mail visible and
Compose hidden, dialog and toast hidden, unread rows marked, the activity
timeline's 5 items, row 6 starred and the row menu closed, the sketch pad's
"1 stroke", its export a `data:image/png` URL, the chart's "Total 1,034 ·
peak 17:00", the toast hidden by `transitionend`, no skeleton left
outside a hidden list and every load finished (the session goes back to
the Inbox before step 44). Natively steps 37, 42 and 44 add their
performance checks. The same steps
in Chrome (puppeteer) give these values.

Natively every step does what the table says and all checks pass;
`node tools/oracle/dash_session.mjs out_chrome --native out_native` replays
the session in Chrome and compares the frames (docs/dashboard-parity.md).
The Sokol host is examples/dashboard_sokol (same page, interactive only).
