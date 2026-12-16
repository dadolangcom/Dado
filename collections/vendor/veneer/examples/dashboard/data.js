// Fernhill Ops: every record the app shows, generated in the page.
// Fernhill Supply Co. and everyone in it are fictitious. A seeded PRNG makes
// every run (Chrome or native) show the same data; "now" is fixed so dates
// format the same everywhere.
'use strict';

const NOW = new Date(2026, 11, 10, 9, 41, 0).getTime();

const DATA = (function () {
  let seed = 20261210;
  function rnd() {
    // mulberry32
    seed = (seed + 0x6D2B79F5) | 0;
    let t = seed;
    t = Math.imul(t ^ (t >>> 15), t | 1);
    t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  }
  function pick(a) { return a[Math.floor(rnd() * a.length)]; }
  function int(lo, hi) { return lo + Math.floor(rnd() * (hi - lo + 1)); }

  const FIRST = ['Ada', 'Bram', 'Celia', 'Dev', 'Elena', 'Farid', 'Greta', 'Hugo', 'Ines', 'Jonah',
    'Kira', 'Luca', 'Maya', 'Nils', 'Odette', 'Pavel', 'Quinn', 'Rosa', 'Sami', 'Tess',
    'Umar', 'Vera', 'Wes', 'Xenia', 'Yusuf', 'Zoe', 'Marek', 'Lena', 'Theo', 'Priya'];
  const LAST = ['Achterberg', 'Bellweather', 'Castellano', 'Dunmore', 'Eskola', 'Fairbairn', 'Gallo',
    'Halvorsen', 'Ibarra', 'Jaskolski', 'Kowalczyk', 'Lindqvist', 'Moreau', 'Nakagawa', 'Okafor',
    'Pellegrini', 'Quist', 'Rasmussen', 'Sorensen', 'Thornbury', 'Uddin', 'Varga', 'Whitlock', 'Yilmaz'];
  // Fictitious partner companies.
  const ORGS = [
    { name: 'Fernhill Supply', domain: 'fernhill.example' },
    { name: 'Larkspur Freight', domain: 'larkspur-freight.example' },
    { name: 'Copperline Parts', domain: 'copperline.example' },
    { name: 'Saltmarsh Packaging', domain: 'saltmarsh.example' },
    { name: 'Ridgeway Logistics', domain: 'ridgeway.example' },
    { name: 'Bluefen Analytics', domain: 'bluefen.example' },
  ];
  const ROLES = ['Account manager', 'Dispatcher', 'Warehouse lead', 'Procurement', 'Finance analyst',
    'Customer success', 'Fleet coordinator', 'Quality engineer', 'Recruiter', 'Operations director'];

  const LABELS = [
    { id: 'finance', name: 'Finance' },
    { id: 'ops', name: 'Operations' },
    { id: 'hiring', name: 'Hiring' },
    { id: 'vendors', name: 'Vendors' },
  ];

  // Subject templates by label; {n} is a number, {site} a warehouse.
  const SITES = ['Harbor St', 'Millbrook', 'East Yard', 'Pinecrest', 'Dockside'];
  const TOPICS = {
    finance: [
      ['Invoice #{n} ready for approval', 'The invoice for last month\'s cross-dock services is attached in the portal and waiting on your sign-off.'],
      ['Q4 budget variance — {site}', 'Spend at {site} came in about 4% over plan, mostly overtime during the peak week.'],
      ['Expense report needs a receipt', 'One line on your November report is missing its receipt; it will bounce back on Friday otherwise.'],
      ['Payment run scheduled for Thursday', 'Treasury has the vendor payment run queued for Thursday morning. Last call for changes.'],
      ['Freight accrual for December', 'Could you confirm the open freight accrual before we close the books?'],
    ],
    ops: [
      ['Dock {n} schedule change', 'We are moving the afternoon inbound window at {site} an hour earlier starting Monday.'],
      ['Carrier delay on route {n}', 'The linehaul out of {site} is running about three hours late due to weather on the pass.'],
      ['Cycle count results — {site}', 'Cycle count accuracy at {site} was 99.2% this week; two SKUs need a recount.'],
      ['Forklift maintenance window', 'Two reach trucks at {site} go in for service on Wednesday; plan picks accordingly.'],
      ['Weekly ops review notes', 'Notes from this morning\'s review are below, with owners next to each action item.'],
      ['Peak staffing plan for {site}', 'Here is the draft staffing plan for the next three weeks. Shout if the shift split looks wrong.'],
    ],
    hiring: [
      ['Interview loop for Shift Lead', 'The candidate for the {site} shift lead role is confirmed for Tuesday. Panel details inside.'],
      ['Offer approved — Dispatcher', 'Good news: the dispatcher offer was approved. Can you share the start date with the team?'],
      ['Referral: warehouse associate', 'A friend of mine is interested in the associate opening at {site}. Resume attached in the ATS.'],
      ['Onboarding checklist for new hires', 'Three new hires start on the 15th. Please make sure badges and safety training are booked.'],
    ],
    vendors: [
      ['Quote for pallet racking', 'Thanks for the walkthrough at {site}. Our quote for the new selective racking is ready.'],
      ['Contract renewal — packaging', 'Our packaging supply agreement renews on January 1. We would like to review volumes first.'],
      ['Shipment {n} delivered', 'Your order {n} was delivered and signed for at the {site} receiving dock.'],
      ['Price update effective January', 'Due to resin costs, stretch-wrap prices will change from January. Details in the table below.'],
      ['Service visit confirmation', 'Our technician will be at {site} on Thursday between 8 and 10 to service the conveyor.'],
    ],
  };

  const BODY_EXTRA = [
    'Let me know if anything here looks off and I will adjust it before end of day.',
    'I have copied the site leads so everyone has the same picture.',
    'If it is easier, we can go through it on a short call tomorrow morning.',
    'No action is needed from you unless the numbers below do not match your records.',
    'Happy to walk through the details — just reply here or ping me on the floor.',
    'The full breakdown is in the shared ops folder under this week\'s date.',
    'Thanks again for turning this around so quickly last time.',
  ];

  function fill(s) {
    return s.replace('{n}', String(int(1040, 9870))).replace(/\{site\}/g, pick(SITES));
  }

  // People: 36 contacts.
  const people = [];
  const usedNames = {};
  while (people.length < 36) {
    const f = pick(FIRST), l = pick(LAST);
    const key = f + ' ' + l;
    if (usedNames[key]) continue;
    usedNames[key] = true;
    const org = people.length < 12 ? ORGS[0] : pick(ORGS);
    people.push({
      id: people.length + 1,
      first: f,
      last: l,
      name: key,
      email: (f + '.' + l).toLowerCase() + '@' + org.domain,
      company: org.name,
      role: pick(ROLES),
      phone: '+1 555 ' + String(int(100, 999)) + ' ' + String(int(1000, 9999)),
      color: int(0, 7),
      favorite: rnd() < 0.2,
      notes: '',
    });
  }

  const ME = { name: 'Dana Whitlock', first: 'Dana', email: 'dana.whitlock@fernhill.example' };

  // 200 messages. Folder mix: inbox 140, sent 18, drafts 5, archive 22, spam 8, trash 7.
  const FOLDER_PLAN = [['inbox', 140], ['sent', 18], ['drafts', 5], ['archive', 22], ['spam', 8], ['trash', 7]];
  const messages = [];
  let t = NOW - 7 * 60 * 1000;
  for (const [folder, count] of FOLDER_PLAN) {
    let ft = t;
    for (let i = 0; i < count; i++) {
      const label = pick(LABELS).id;
      const tpl = pick(TOPICS[label]);
      const who = pick(people);
      const first = fill(tpl[1]);
      const body = [first, fill(pick(BODY_EXTRA))];
      if (rnd() < 0.5) {
        const extra = fill(pick(BODY_EXTRA));
        if (body.indexOf(extra) < 0) body.push(extra);
      }
      const spam = folder === 'spam';
      const subject = spam ? pick(['You have won a pallet of prizes', 'Final notice: renew your domain now', 'Cheap forklift parts!!!', 'Re: invoice (urgent)']) : fill(tpl[0]);
      messages.push({
        id: messages.length + 1,
        folder,
        label: spam ? '' : label,
        from: folder === 'sent' || folder === 'drafts' ? ME : who,
        to: folder === 'sent' || folder === 'drafts' ? who : ME,
        subject,
        body: spam ? ['This message looked suspicious and was moved to Spam.', 'Do not click links or reply with personal details.'] : body,
        date: ft,
        unread: folder === 'inbox' ? rnd() < (i < 20 ? 0.6 : 0.12) : false,
        starred: rnd() < 0.1,
        selected: false,
      });
      ft -= int(6, 300) * 60 * 1000 + (i > 12 ? int(0, 14) * 60 * 60 * 1000 : 0);
    }
    t -= int(1, 3) * 60 * 60 * 1000;
  }

  // Overview figures, per period.
  const PERIODS = {
    '7d': {
      label: 'Last 7 days',
      kpis: [
        { name: 'Shipments', value: '1,284', delta: '+8.2%', up: true, good: true, note: 'vs. previous 7 days' },
        { name: 'On-time delivery', value: '96.4%', delta: '+1.1 pt', up: true, good: true, note: 'target 95%' },
        { name: 'Open tickets', value: '37', delta: '−12', up: false, good: true, note: '5 high priority' },
        { name: 'Revenue', value: '$482.6k', delta: '−2.4%', up: false, good: false, note: 'vs. previous 7 days' },
      ],
      chartTitle: 'Shipments per day',
      bars: [['Thu', 162], ['Fri', 198], ['Sat', 121], ['Sun', 88], ['Mon', 231], ['Tue', 247], ['Wed', 237]],
    },
    '30d': {
      label: 'Last 30 days',
      kpis: [
        { name: 'Shipments', value: '5,302', delta: '+4.7%', up: true, good: true, note: 'vs. previous 30 days' },
        { name: 'On-time delivery', value: '95.1%', delta: '−0.3 pt', up: false, good: false, note: 'target 95%' },
        { name: 'Open tickets', value: '37', delta: '+6', up: true, good: false, note: '5 high priority' },
        { name: 'Revenue', value: '$2.04M', delta: '+3.9%', up: true, good: true, note: 'vs. previous 30 days' },
      ],
      chartTitle: 'Shipments per week',
      bars: [['Nov 12', 1180], ['Nov 19', 1342], ['Nov 26', 1096], ['Dec 3', 1284], ['Dec 10', 400]],
    },
    'q4': {
      label: 'This quarter',
      kpis: [
        { name: 'Shipments', value: '14,960', delta: '+11.0%', up: true, good: true, note: 'vs. Q3' },
        { name: 'On-time delivery', value: '95.8%', delta: '+0.6 pt', up: true, good: true, note: 'target 95%' },
        { name: 'Open tickets', value: '37', delta: '−21', up: false, good: true, note: '5 high priority' },
        { name: 'Revenue', value: '$5.71M', delta: '+6.2%', up: true, good: true, note: 'vs. Q3' },
      ],
      chartTitle: 'Shipments per month',
      bars: [['Oct', 5410], ['Nov', 6214], ['Dec', 3336]],
    },
  };

  const GOALS = [
    { name: 'Reduce dock-to-stock time', value: 72, note: '72% of target' },
    { name: 'Roll out handheld scanners', value: 45, note: '9 of 20 sites' },
    { name: 'Cut packaging waste', value: 88, note: '88% of target' },
  ];
  const CAPACITY = [
    { site: 'Harbor St', value: 0.62 },
    { site: 'Millbrook', value: 0.81 },
    { site: 'East Yard', value: 0.94 },
    { site: 'Pinecrest', value: 0.38 },
  ];

  const TASKS = [
    { id: 1, text: 'Approve Larkspur invoice #4471', due: 'Today', prio: 'high', done: false },
    { id: 2, text: 'Review East Yard capacity plan', due: 'Today', prio: 'high', done: false },
    { id: 3, text: 'Send peak staffing plan to site leads', due: 'Tomorrow', prio: 'med', done: true },
    { id: 4, text: 'Book forklift recertification', due: 'Dec 14', prio: 'med', done: false },
    { id: 5, text: 'Draft packaging contract questions', due: 'Dec 16', prio: 'low', done: false },
    { id: 6, text: 'Update carrier scorecards', due: 'Dec 18', prio: 'low', done: true },
  ];

  const ACTIVITY = [
    { who: 'Elena Castellano', what: 'closed ticket #2291 (damaged pallet)', when: '12 min ago', kind: 'ok' },
    { who: 'Route 18', what: 'delayed 3 h — weather on the pass', when: '38 min ago', kind: 'warn' },
    { who: 'Hugo Gallo', what: 'approved PO-7781 for stretch wrap', when: '1 h ago', kind: 'info' },
    { who: 'East Yard', what: 'reached 94% capacity', when: '2 h ago', kind: 'bad' },
    { who: 'Maya Okafor', what: 'added 3 shift-lead candidates', when: 'Yesterday', kind: 'info' },
  ];

  return { NOW, ME, LABELS, people, messages, PERIODS, GOALS, CAPACITY, TASKS, ACTIVITY, SITES };
})();
