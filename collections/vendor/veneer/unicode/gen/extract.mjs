// Extracts the extra Unicode 16.0 properties gen.py needs from the `@unicode/unicode-16.0.0`
// npm package (the same package third_party/data/unicode was extracted from).
// usage: node unicode/gen/extract.mjs <pkgdir> unicode/gen/data
// Writes "START END Value" hex ranges, sorted, for General_Category (leaf values only)
// and Indic_Conjunct_Break.
import fs from 'fs'; import path from 'path';
const [pkg, out] = process.argv.slice(2);
fs.mkdirSync(out, {recursive: true});
const GC_LEAVES = new Set(['Close_Punctuation', 'Connector_Punctuation', 'Control', 'Currency_Symbol',
  'Dash_Punctuation', 'Decimal_Number', 'Enclosing_Mark', 'Final_Punctuation', 'Format',
  'Initial_Punctuation', 'Letter_Number', 'Line_Separator', 'Lowercase_Letter', 'Math_Symbol',
  'Modifier_Letter', 'Modifier_Symbol', 'Nonspacing_Mark', 'Open_Punctuation', 'Other_Letter',
  'Other_Number', 'Other_Punctuation', 'Other_Symbol', 'Paragraph_Separator', 'Private_Use',
  'Space_Separator', 'Spacing_Mark', 'Surrogate', 'Titlecase_Letter', 'Unassigned', 'Uppercase_Letter']);
async function ranges(prop, keep) {
  const dir = path.join(pkg, prop); const lines = [];
  for (const v of fs.readdirSync(dir).sort()) {
    if (keep && !keep.has(v)) continue;
    const f = path.join(dir, v, 'code-points.mjs'); if (!fs.existsSync(f)) continue;
    const cps = (await import('file://' + path.resolve(f))).default; let s = null, p = null;
    const flush = () => { if (s !== null) lines.push([s, p, v]); };
    for (const c of cps) { if (p !== null && c === p + 1) { p = c; continue; } flush(); s = p = c; }
    flush();
  }
  lines.sort((a, b) => a[0] - b[0]);
  fs.writeFileSync(path.join(out, prop + '.txt'), lines.map(([a, b, v]) => `${a.toString(16).toUpperCase()} ${b.toString(16).toUpperCase()} ${v}`).join('\n') + '\n');
  console.log(prop, lines.length, 'ranges');
}
await ranges('General_Category', GC_LEAVES);
await ranges('Indic_Conjunct_Break', new Set(['Consonant', 'Extend', 'Linker']));
// Binary properties for Final_Sigma (Cased, Case_Ignorable).
async function binary(name) {
  const f = path.resolve(pkg, 'Binary_Property', name, 'code-points.mjs');
  const cps = (await import('file://' + f)).default; const lines = []; let s = null, p = null;
  for (const c of cps) { if (p !== null && c === p + 1) { p = c; continue; } if (s !== null) lines.push(`${s.toString(16).toUpperCase()} ${p.toString(16).toUpperCase()}`); s = p = c; }
  if (s !== null) lines.push(`${s.toString(16).toUpperCase()} ${p.toString(16).toUpperCase()}`);
  fs.writeFileSync(path.join(out, name + '.txt'), lines.join('\n') + '\n'); console.log(name, lines.length);
}
await binary('Cased'); await binary('Case_Ignorable');
// <wide> and <narrow> compatibility decompositions, for text-transform: full-width.
for (const kind of ['Wide', 'Narrow']) {
  const f = path.resolve(pkg, 'Decomposition_Mapping', kind, 'code-points.mjs');
  const map = (await import('file://' + f)).default;
  const lines = [...map.entries()].map(([k, v]) => `${k.toString(16).toUpperCase()} ${(Array.isArray(v) ? v : [...String(v)].map(c => c.codePointAt(0))).map(c => c.toString(16).toUpperCase()).join(' ')}`);
  fs.writeFileSync(path.join(out, 'Decomposition_' + kind + '.txt'), lines.join('\n') + '\n'); console.log(kind, lines.length);
}
