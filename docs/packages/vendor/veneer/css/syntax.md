<!-- dadoc 1.0.0-rc.10.3 -->
<!-- self-hosted (tools/dadoc) -->
# vendor:veneer/css/syntax

The diagnostic codes this package reports (CSS00xx: syntax errors, every
one invalid in every browser, so severity Error). `docs/codes/` explains each.

## Declarations

139 declarations, 59 public.

* `const []const char8 CSS_UNCLOSED_COMMENT = "CSS0001"` — Tokenizer.
* `const []const char8 CSS_EOF_IN_STRING = "CSS0002"`
* `const []const char8 CSS_NEWLINE_IN_STRING = "CSS0003"`
* `const []const char8 CSS_BAD_URL_CHAR = "CSS0004"`
* `const []const char8 CSS_BAD_URL_SPACE = "CSS0005"`
* `const []const char8 CSS_BAD_URL_ESCAPE = "CSS0006"`
* `const []const char8 CSS_EOF_IN_URL = "CSS0007"`
* `const []const char8 CSS_ESCAPED_NEWLINE = "CSS0008"`
* `const []const char8 CSS_EOF_IN_ESCAPE = "CSS0009"`
* `const []const char8 CSS_UNCLOSED_BLOCK = "CSS0010"` — Block structure.
* `const []const char8 CSS_STRAY_CLOSE = "CSS0011"`
* `const []const char8 CSS_RULE_NO_BLOCK = "CSS0020"` — Rules.
* `const []const char8 CSS_AT_RULE_EOF = "CSS0021"`
* `const []const char8 CSS_DECLS_OUTSIDE_RULE = "CSS0022"`
* `const []const char8 CSS_CUSTOM_PROPERTY_RULE = "CSS0023"`
* `const []const char8 CSS_DECL_NO_COLON = "CSS0030"` — Declarations.
* `const []const char8 CSS_DECL_NO_NAME = "CSS0031"`
* `const []const char8 CSS_EMPTY_VALUE = "CSS0032"`
* `const []const char8 CSS_BAD_IMPORTANT = "CSS0033"`
* `const []const char8 CSS_MISSING_SEMICOLON = "CSS0034"`
* `ref []char8 snippet([]const char8 text, i32 max)` — `text` for a message: whitespace runs collapsed to one space, trimmed,…
* `const bool ED_NON_ASCII_IDENT = true` — Whether "non-ASCII ident code point" follows the current Editor's Draft…
* `f64 convert_number([]const char8 repr)` — §4.3.13: convert a number's representation (sign, integer part,…
* `enum i32 TokenKind` — The token types of CSS Syntax 3 §4, plus `Eof`, which ends every token…
* `type Token` — One token. Which slots mean something depends on `kind`.
* `type Range: (i32 begin, i32 end)` — A half-open range of indices [begin, end): tokens (a list of component…
* `enum i32 RuleKind` — What a rule is.
* `type Rule` — One rule.
* `type Decl` — One declaration `name: value [!important]`.
* `type Stylesheet` — The parsed form of one source text. What is filled in depends on the…
* `[]const char8 Stylesheet.pool_text(^self, i32 begin, i32 len)` — The pool text at (begin, len).
* `Token Stylesheet.at(^self, i32 i)` — The token at index `i`; the final `Eof` for any index past the end.
* `TokenKind Stylesheet.kind(^self, i32 i)` — The kind of the token at `i` (`Eof` past the end).
* `[]const char8 Stylesheet.text(^self, i32 i)` — The unescaped text of token `i` (ident, function name, at-keyword…
* `bool Stylesheet.is_ident(^self, i32 i, []const char8 name)` — Whether token `i` is an ident equal to `name`, ASCII case-insensitively.
* `bool Stylesheet.is_function(^self, i32 i, []const char8 name)` — Whether token `i` is a function token named `name` (case-insensitive).
* `bool Stylesheet.is_delim(^self, i32 i, i32 c)` — Whether token `i` is a delim token with code point `c`.
* `i32 Stylesheet.skip_ws(^self, i32 i, i32 end)` — The first index at or after `i` (and before `end`) that is not a…
* `i32 Stylesheet.next_cv(^self, i32 i, i32 end)` — The index just past the component value that starts at token `i`: past…
* `i32 Stylesheet.next_item(^self, i32 i, i32 end)` — The start of the next non-whitespace component value after the one at…
* `Range Stylesheet.contents(^self, i32 i)` — The tokens inside the block or function opened at token `i`: from just…
* `Range Stylesheet.trim(^self, Range r)` — `r` without leading and trailing whitespace tokens.
* `base.Span Stylesheet.span_of(^self, Range r)` — The source span of the tokens in `r` (empty, at the next token's…
* `i32 Stylesheet.count_items(^self, Range r)` — Number of component values in `r`, whitespace not counted.
* `ref []Range Stylesheet.split_commas(^self, Range r)` — Splits `r` at its top-level comma tokens: one range per group (the…
* `[]const char8 Stylesheet.rule_name(^self, i32 rule)` — An at-rule's name (without `@`, unescaped); empty for other rules.
* `[]i32 Stylesheet.children(^self, i32 rule)` — The child rule indices of `rule`.
* `[]const char8 Stylesheet.decl_name(^self, i32 decl)` — A declaration's property name (unescaped, as written).
* `void Stylesheet.free(^self)` — Frees every array. Not needed under a document arena.
* `bool is_opener(TokenKind k)` — Whether a token kind opens a block: `(`, `[`, `{` or a function token.
* `bool is_closer(TokenKind k)` — Whether a token kind closes a block: `)`, `]` or `}`.
* `TokenKind mirror(TokenKind k)` — The close token kind that ends a block opened by `k` (`)` for a function).
* `Stylesheet parse_stylesheet(^diag.Sources sources, i32 source, ^diag.List diags)` — "Parse a stylesheet" (§5.4.3): the tokens, the rules (top-level ones in…
* `Stylesheet parse_block_contents(^diag.Sources sources, i32 source, ^diag.List diags)` — "Parse a block's contents" (§5.4.5), for `style=""` attributes: the…
* `Stylesheet parse_declarations(^diag.Sources sources, i32 source, ^diag.List diags)` — `parse_block_contents` under the name of the older "parse a list of…
* `Stylesheet parse_component_values(^diag.Sources sources, i32 source, ^diag.List diags)` — "Parse a list of component values" (§5.4.9): every token, in `values`.
* `Stylesheet parse_comma_separated(^diag.Sources sources, i32 source, ^diag.List diags)` — "Parse a comma-separated list of component values" (§5.4.10): `values`
* `Stylesheet tokenize(^diag.Sources sources, i32 source, ^diag.List diags)` — Tokenize only (§4), for text produced after var() substitution: `tokens`
* `i32 parse_declaration(^Stylesheet s, ^diag.Sources sources, Range r)` — "Parse a declaration" (§5.4.7) over the tokens `r` of a sheet that is…
