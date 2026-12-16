#!/usr/bin/env python3
"""Writes tests/perf/dashboard_like.html: a large, dashboard-shaped page
within Veneer's subset (SUBSET.md), for tools/bench.

    python3 tests/perf/gen_dashboard.py > tests/perf/dashboard_like.html

Deterministic (a fixed pseudo-random sequence), so the page and its
numbers are stable. Shape: a header, a sidebar with 20 nav items, an inbox
list of 300 rows (avatar initials, sender, subject + snippet with
text-overflow: ellipsis, date, unread state, hover styles), a reading pane
with several paragraphs and a composer (tabindex=0, :focus-within), and a
settings section made of divs. About 2,000 elements and 300 style rules.
"""

import sys

ROWS = 300
NAV = 20

FIRST = ["Ada", "Grace", "Linus", "Margaret", "Ken", "Barbara", "Dennis", "Frances",
         "Alan", "Radia", "Edsger", "Hedy", "Donald", "Sophie", "Tim", "Katherine",
         "John", "Lynn", "Guido", "Shafi", "Bjarne", "Anita", "Niklaus", "Jean"]
LAST = ["Lovelace", "Hopper", "Torvalds", "Hamilton", "Thompson", "Liskov", "Ritchie",
        "Allen", "Turing", "Perlman", "Dijkstra", "Lamarr", "Knuth", "Wilson",
        "Berners-Lee", "Johnson", "Backus", "Conway", "van Rossum", "Goldwasser",
        "Stroustrup", "Borg", "Wirth", "Sammet"]
SUBJECTS = ["Quarterly revenue review", "Re: onboarding checklist", "Invoice #{n} overdue",
            "Design sync notes", "Fwd: travel itinerary", "Security patch rollout",
            "Team offsite planning", "Customer escalation: ticket {n}", "Weekly metrics digest",
            "Hiring pipeline update", "Re: API deprecation timeline", "Budget approval needed",
            "Lunch on Thursday?", "Release candidate {n} is out", "Contract renewal draft",
            "Incident postmortem", "Board deck feedback", "Re: vendor shortlist"]
SNIPPETS = ["Hi all, attached are the figures we discussed in yesterday's meeting; please take a look before Friday so we can finalize the numbers.",
            "Just a reminder that the deadline for submitting your expense reports is approaching, and finance needs them by end of week.",
            "I went through the proposal and left a few comments inline. Overall it looks solid but the timeline seems optimistic to me.",
            "Can we move our one-on-one to Wednesday afternoon? Something came up on Tuesday that I cannot reschedule.",
            "The build is green again after the flaky test fix landed. Thanks to everyone who helped dig into the root cause.",
            "Following up on the thread from last week: legal has approved the new terms, so we can send the contract out.",
            "Here is the summary of customer feedback from the last sprint, grouped by theme and sorted by frequency."]
LABELS = ["work", "finance", "travel", "people", "ops", "legal", "design", "eng"]
NAV_ITEMS = ["Inbox", "Starred", "Snoozed", "Sent", "Drafts", "Scheduled", "All mail", "Spam",
             "Trash", "Finance", "Travel", "Receipts", "Projects", "Team", "Clients",
             "Newsletters", "Notifications", "Archive", "Follow up", "Reports"]


class Rand:
    def __init__(self, seed):
        self.s = seed

    def next(self, n):
        self.s = (self.s * 1103515245 + 12345) & 0x7FFFFFFF
        return self.s % n


def css():
    out = []
    add = out.append
    add(""":root {
  --bg: #f6f7f9; --panel: #ffffff; --ink: #1d2430; --muted: #6b7380;
  --line: #e3e6eb; --accent: #2f6fde; --accent-ink: #ffffff; --hover: #eef3fc;
  --unread: #10192b; --selected: #dce8fb; --danger: #c83a3a; --ok: #2c8a4b;
  --row-h: 56px; --pad: 12px; --side-w: 232px; --font: 14px;
}""")
    add("* { box-sizing: border-box; }")
    add("html, body { margin: 0; padding: 0; }")
    add("body { font-family: sans-serif; font-size: var(--font); color: var(--ink); background: var(--bg); line-height: 1.4; }")
    add(".app { display: flex; flex-direction: column; min-height: 100vh; }")
    add(".topbar { display: flex; align-items: center; height: 56px; padding: 0 16px; background: var(--panel); border-bottom: 1px solid var(--line); gap: 16px; }")
    add(".brand { font-weight: 700; font-size: 18px; width: calc(var(--side-w) - 32px); color: var(--accent); }")
    add(".search { flex: 1; display: flex; align-items: center; height: 36px; padding: 0 12px; background: var(--bg); border: 1px solid var(--line); color: var(--muted); }")
    add(".search:hover { border-color: var(--accent); }")
    add(".top-actions { display: flex; gap: 8px; }")
    add(".icon-btn { width: 32px; height: 32px; display: flex; align-items: center; justify-content: center; border: 1px solid var(--line); color: var(--muted); }")
    add(".icon-btn:hover { background: var(--hover); color: var(--ink); }")
    add(".me { width: 32px; height: 32px; display: flex; align-items: center; justify-content: center; background: var(--accent); color: var(--accent-ink); font-weight: 700; }")
    add(".body { display: flex; flex: 1; align-items: flex-start; }")
    add(".sidebar { width: var(--side-w); flex: none; padding: 12px 8px; }")
    add(".compose-btn { display: block; margin: 0 8px 12px; padding: 10px 16px; background: var(--accent); color: var(--accent-ink); font-weight: 600; text-align: center; }")
    add(".compose-btn:hover { background: #2259bd; }")
    add(".nav { display: flex; flex-direction: column; }")
    add(".nav-item { display: flex; align-items: center; height: 32px; padding: 0 12px; color: var(--ink); gap: 10px; }")
    add(".nav-item:hover { background: var(--hover); }")
    add(".nav-item.active { background: var(--selected); font-weight: 700; }")
    add(".nav-item .count { margin-left: auto; font-size: 12px; color: var(--muted); }")
    add(".nav-item.active .count { color: var(--accent); }")
    add(".nav-dot { width: 8px; height: 8px; flex: none; background: var(--line); }")
    add(".nav-section { margin: 16px 12px 4px; font-size: 11px; text-transform: uppercase; letter-spacing: 0.06em; color: var(--muted); }")
    add(".main { flex: 1; min-width: 0; display: flex; align-items: flex-start; gap: 12px; padding: 12px 12px 12px 0; }")
    add(".inbox { flex: 1 1 0; min-width: 0; background: var(--panel); border: 1px solid var(--line); }")
    add(".toolbar { display: flex; align-items: center; height: 44px; padding: 0 var(--pad); border-bottom: 1px solid var(--line); gap: 8px; color: var(--muted); }")
    add(".toolbar .spacer { flex: 1; }")
    add(".tab { padding: 4px 10px; border-bottom: 2px solid transparent; }")
    add(".tab:hover { color: var(--ink); }")
    add(".tab.on { color: var(--accent); border-bottom-color: var(--accent); }")
    add(".list { display: flex; flex-direction: column; }")
    add(".row { display: flex; align-items: center; height: var(--row-h); padding: 0 var(--pad); gap: 12px; border-bottom: 1px solid var(--line); background: var(--panel); }")
    add(".row:hover { background: var(--hover); }")
    add(".row:hover .date { display: none; }")
    add(".row:hover .row-actions { display: flex; }")
    add(".row.selected { background: var(--selected); }")
    add(".row.unread .sender, .row.unread .subject { font-weight: 700; color: var(--unread); }")
    add(".row.unread { border-left: 3px solid var(--accent); }")
    add(".row.flagged { border-left: 3px solid var(--danger); }")
    add(".avatar { width: 32px; height: 32px; flex: none; display: flex; align-items: center; justify-content: center; font-size: 12px; font-weight: 700; color: #ffffff; }")
    add(".sender { width: 160px; flex: none; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }")
    add(".text { flex: 1; min-width: 0; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; color: var(--muted); }")
    add(".subject { font-weight: 400; color: var(--ink); }")
    add(".label { margin-left: 6px; padding: 0 6px; font-size: 11px; border: 1px solid currentcolor; }")
    add(".date { width: 64px; flex: none; text-align: right; font-size: 12px; color: var(--muted); }")
    add(".row.unread .date { color: var(--ink); font-weight: 700; }")
    add(".row-actions { display: none; width: 64px; flex: none; text-align: right; font-size: 12px; color: var(--accent); }")
    add(".row-actions:hover { text-decoration: underline; }")
    add(".row.starred .sender { color: #a87800; }")
    add(".pane { width: 420px; flex: none; background: var(--panel); border: 1px solid var(--line); padding: 20px; }")
    add(".pane h1 { margin: 0 0 8px; font-size: 20px; }")
    add(".pane .meta { display: flex; gap: 8px; align-items: center; color: var(--muted); font-size: 12px; margin-bottom: 16px; }")
    add(".pane p { margin: 0 0 12px; }")
    add(".pane blockquote { margin: 0 0 12px; padding-left: 12px; border-left: 3px solid var(--line); color: var(--muted); }")
    add(".pane ul { margin: 0 0 12px; padding-left: 20px; }")
    add(".composer { margin-top: 16px; border: 1px solid var(--line); }")
    add(".composer:focus-within { border-color: var(--accent); outline: 2px solid var(--selected); }")
    add(".composer .field { min-height: 96px; padding: 10px; white-space: pre-wrap; }")
    add(".composer .field:focus { background: #fbfcff; }")
    add(".composer .bar { display: flex; align-items: center; padding: 6px 10px; gap: 8px; border-top: 1px solid var(--line); color: var(--muted); font-size: 12px; }")
    add(".composer .send { margin-left: auto; padding: 4px 14px; background: var(--accent); color: var(--accent-ink); }")
    add(".composer .send:hover { background: #2259bd; }")
    add(".settings { margin-top: 20px; }")
    add(".settings h2 { margin: 0 0 8px; font-size: 16px; }")
    add(".group { border: 1px solid var(--line); margin-bottom: 12px; }")
    add(".group:focus-within { border-color: var(--accent); }")
    add(".group-title { padding: 8px 12px; font-weight: 600; background: var(--bg); border-bottom: 1px solid var(--line); }")
    add(".field-row { display: flex; align-items: center; padding: 8px 12px; gap: 12px; }")
    add(".field-row + .field-row { border-top: 1px solid var(--line); }")
    add(".field-row:hover { background: var(--hover); }")
    add(".field-label { width: 140px; flex: none; color: var(--muted); }")
    add(".fake-input { flex: 1; min-width: 0; height: 28px; padding: 4px 8px; border: 1px solid var(--line); background: var(--panel); white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }")
    add(".fake-input:hover { border-color: var(--muted); }")
    add(".fake-input:focus { border-color: var(--accent); outline: 1px solid var(--accent); }")
    add(".toggle { width: 36px; height: 20px; flex: none; padding: 2px; background: var(--line); display: flex; }")
    add(".toggle::after { content: \"\"; width: 16px; height: 16px; background: var(--panel); }")
    add(".toggle.on { background: var(--ok); justify-content: flex-end; }")
    add(".hint { font-size: 12px; color: var(--muted); }")
    add(".status { position: relative; padding: 8px 16px; border-top: 1px solid var(--line); background: var(--panel); color: var(--muted); font-size: 12px; display: flex; gap: 16px; }")
    add(".status .ok { color: var(--ok); }")
    add(".status .err { color: var(--danger); }")
    add("body.compact { --row-h: 40px; --pad: 8px; }")
    add("body.compact .label { display: none; }")
    add("body.dark { --bg: #14171c; --panel: #1c2027; --ink: #e6e8eb; --muted: #9aa3ad; --line: #2c323b; --hover: #252b35; --selected: #23324d; --unread: #ffffff; }")
    add(".flagged .date { color: var(--danger); }")
    # Avatar colours, labels and utilities: the long tail a real app's sheet has.
    palette = ["#d0473f", "#2f6fde", "#2c8a4b", "#8a4bd0", "#d08a2c", "#2ca3a3", "#a32c6f", "#5b6b7f",
               "#3f8ad0", "#6fa32c", "#d02c8a", "#4b5bd0", "#a36f2c", "#2cd08a", "#7f5b6b", "#d06f6f"]
    for i, c in enumerate(palette):
        add(".av-%d { background: %s; }" % (i, c))
    for i, l in enumerate(LABELS):
        add(".label-%s { color: %s; }" % (l, palette[(i * 3) % len(palette)]))
        add(".row:hover .label-%s { background: %s; color: #ffffff; border-color: %s; }" % (l, palette[(i * 3) % len(palette)], palette[(i * 3) % len(palette)]))
    for side, prop in (("t", "top"), ("b", "bottom"), ("l", "left"), ("r", "right")):
        for n in range(0, 7):
            add(".m%s-%d { margin-%s: %dpx; }" % (side, n, prop, n * 4))
            add(".p%s-%d { padding-%s: %dpx; }" % (side, n, prop, n * 4))
    for n in range(1, 9):
        add(".gap-%d { gap: %dpx; }" % (n, n * 2))
        add(".h-%d { height: %dpx; }" % (n, n * 8))
    for n in range(1, 17):
        add(".w-%d { width: %dpx; }" % (n, n * 16))
    for n, lh in enumerate([1.0, 1.2, 1.4, 1.5, 1.6, 2.0]):
        add(".lh-%d { line-height: %s; }" % (n, lh))
    for i in range(len(NAV_ITEMS)):
        add('.nav-item[data-i="%d"] .nav-dot { background: %s; }' % (i, palette[i % len(palette)]))
        add('.sidebar .nav-item[data-i="%d"]:hover .count { color: %s; }' % (i, palette[(i + 5) % len(palette)]))
    for n, sz in enumerate([11, 12, 13, 14, 16, 18, 20, 24]):
        add(".fs-%d { font-size: %dpx; }" % (n, sz))
    for w in (300, 400, 500, 600, 700):
        add(".fw-%d { font-weight: %d; }" % (w, w))
    for name, val in (("muted", "var(--muted)"), ("ink", "var(--ink)"), ("accent", "var(--accent)"),
                      ("danger", "var(--danger)"), ("ok", "var(--ok)")):
        add(".c-%s { color: %s; }" % (name, val))
        add(".bg-%s { background: %s; }" % (name, val))
        add(".bd-%s { border: 1px solid %s; }" % (name, val))
    add(".flex { display: flex; } .col { flex-direction: column; } .grow { flex: 1; } .none { display: none; }")
    add(".center { align-items: center; } .between { justify-content: space-between; } .end { justify-content: flex-end; }")
    add(".nowrap { white-space: nowrap; } .ellipsis { overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }")
    add(".upper { text-transform: uppercase; } .italic { font-style: italic; } .underline { text-decoration: underline; }")
    add("@media (max-width: 900px) { .pane { display: none; } .sender { width: 120px; } }")
    add("@media (max-width: 640px) { .sidebar { display: none; } .label { display: none; } }")
    return "\n".join(out)


def initials(name):
    parts = name.split(" ")
    return (parts[0][0] + parts[-1][0]).upper()


def main():
    r = Rand(20261210)
    w = []
    a = w.append
    a("<!DOCTYPE html>")
    a('<html lang="en"><head><meta charset="utf-8"><title>Inbox - dashboard_like</title>')
    a("<style>")
    a(css())
    a("</style></head>")
    a('<body><div class="app">')
    # Header.
    a('<header class="topbar"><div class="brand">Mailroom</div>'
      '<div class="search" id="search" tabindex="0">Search mail, people and files</div>'
      '<div class="top-actions">')
    for t in ("?", "!", "#", "+"):
        a('<div class="icon-btn">%s</div>' % t)
    a('</div><div class="me">ME</div></header>')
    a('<div class="body">')
    # Sidebar.
    a('<nav class="sidebar" id="sidebar"><div class="compose-btn" id="compose">Compose</div><div class="nav">')
    for i, item in enumerate(NAV_ITEMS):
        if i == 9:
            a('<div class="nav-section">Labels</div>')
        cls = "nav-item active" if i == 0 else "nav-item"
        cnt = r.next(120) if i % 3 != 2 else 0
        a('<div class="%s" data-i="%d"><span class="nav-dot"></span><span>%s</span>%s</div>'
          % (cls, i, item, '<span class="count">%d</span>' % cnt if cnt else ""))
    a("</div></nav>")
    a('<main class="main"><section class="inbox" id="inbox">')
    a('<div class="toolbar"><span class="tab on">Primary</span><span class="tab">Social</span>'
      '<span class="tab">Updates</span><span class="spacer"></span><span id="range">1-300 of 4,182</span></div>')
    a('<div class="list" id="list">')
    for i in range(ROWS):
        name = FIRST[r.next(len(FIRST))] + " " + LAST[r.next(len(LAST))]
        subj = SUBJECTS[r.next(len(SUBJECTS))].replace("{n}", str(1000 + r.next(9000)))
        snip = SNIPPETS[r.next(len(SNIPPETS))]
        unread = r.next(3) == 0
        starred = r.next(7) == 0
        flagged = r.next(11) == 0
        cls = ["row"]
        if unread:
            cls.append("unread")
        if starred:
            cls.append("starred")
        if flagged:
            cls.append("flagged")
        label = ""
        if r.next(4) == 0:
            l = LABELS[r.next(len(LABELS))]
            label = '<span class="label label-%s">%s</span>' % (l, l)
        hour = 8 + (ROWS - i) % 10
        date = ("%d:%02d" % (hour, r.next(60))) if i < 40 else ("Nov %d" % (30 - (i // 12) % 29))
        a('<div class="%s" id="m%d" data-i="%d"><span class="avatar av-%d">%s</span><span class="sender">%s</span>'
          '<span class="text"><b class="subject">%s</b>%s - %s</span>'
          '<span class="date">%s</span><span class="row-actions">Archive</span></div>'
          % (" ".join(cls), i, i, r.next(16), initials(name), name, subj, label, snip, date))
    a("</div></section>")
    # Reading pane.
    a('<aside class="pane" id="pane"><h1 id="pane-subject">Quarterly revenue review</h1>'
      '<div class="meta"><span class="avatar av-1">GH</span><span id="pane-from">Grace Hopper</span>'
      '<span>to me</span><span class="grow"></span><span>9:41</span></div>')
    for k in range(6):
        a("<p>%s %s</p>" % (SNIPPETS[k % len(SNIPPETS)], SNIPPETS[(k + 3) % len(SNIPPETS)]))
        if k == 2:
            a("<blockquote>%s</blockquote>" % SNIPPETS[5])
            a("<ul><li>Revenue up 12% quarter over quarter</li><li>Churn flat at 2.1%</li>"
              "<li>Two enterprise renewals pending</li><li>Hiring plan on track</li></ul>")
    a('<div class="composer" id="composer-box"><div class="field" id="composer" tabindex="0"></div>'
      '<div class="bar"><span id="chars">0 characters</span><span id="draft">Draft not saved</span>'
      '<span class="send" id="send">Send</span></div></div>')
    # Settings, from divs (form controls are not rendered yet).
    a('<div class="settings" id="settings"><h2>Settings</h2>')
    groups = [("Account", ["Display name", "Email", "Signature", "Reply-to", "Time zone", "Language"]),
              ("Notifications", ["Desktop alerts", "Sound", "Mobile push", "Digest email", "Mentions only"]),
              ("Appearance", ["Theme", "Density", "Reading pane", "Font size", "Avatars"]),
              ("Privacy", ["Read receipts", "External images", "Tracking protection", "Two-factor"])]
    for gi, (title, fields) in enumerate(groups):
        a('<div class="group" id="g%d"><div class="group-title">%s</div>' % (gi, title))
        for fi, f in enumerate(fields):
            if (gi + fi) % 2 == 0:
                ctl = '<div class="fake-input" tabindex="0">%s value for the %s setting</div>' % (f, title.lower())
            else:
                ctl = '<div class="toggle%s" data-toggle="1"></div><span class="hint">%s</span>' % (
                    " on" if fi % 3 == 0 else "", "Applies to all devices" if fi % 2 else "Recommended")
            a('<div class="field-row"><span class="field-label">%s</span>%s</div>' % (f, ctl))
        a("</div>")
    a("</div></aside></main></div>")
    a('<footer class="status" id="status"><span class="ok">Connected</span><span id="sync">Synced just now</span>'
      '<span id="sel">No message selected</span><span class="grow"></span><span>Storage 41% of 15 GB</span></footer>')
    a("</div>")
    a("<script>")
    a(SCRIPT)
    a("</script>")
    a("</body></html>")
    sys.stdout.write("\n".join(w) + "\n")


SCRIPT = r"""
(function () {
  var list = document.getElementById('list');
  var selected = null;
  list.addEventListener('click', function (e) {
    var row = e.target.closest('.row');
    if (!row) return;
    if (selected) selected.classList.remove('selected');
    selected = row;
    row.classList.add('selected');
    row.classList.remove('unread');
    document.getElementById('pane-subject').textContent = row.querySelector('.subject').textContent;
    document.getElementById('pane-from').textContent = row.querySelector('.sender').textContent;
    document.getElementById('sel').textContent = 'Message ' + row.getAttribute('data-i') + ' selected';
  });
  var nav = document.getElementById('sidebar');
  nav.addEventListener('click', function (e) {
    var item = e.target.closest('.nav-item');
    if (!item) return;
    var on = nav.querySelector('.nav-item.active');
    if (on) on.classList.remove('active');
    item.classList.add('active');
  });
  document.getElementById('settings').addEventListener('click', function (e) {
    var t = e.target.closest('.toggle');
    if (t) t.classList.toggle('on');
  });
  var composer = document.getElementById('composer');
  var typed = 0;
  composer.addEventListener('keydown', function () {
    typed += 1;
    document.getElementById('chars').textContent = typed + ' characters';
  });
})();
"""

if __name__ == "__main__":
    main()
