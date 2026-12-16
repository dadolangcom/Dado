<!-- dadoc 1.0.0-rc.10.3 -->
<!-- self-hosted (tools/dadoc) -->
# vendor:veneer/source

## Declarations

52 declarations, 18 public.

* `type SourceStyle` — One `<style>` element's raw text in the HTML: `[begin, end)`.
* `type SourceAttr` — One `style` attribute's value in the HTML: `[begin, end)` is between the…
* `type SourceScript` — One HTML `<script>` element in the HTML.
* `type HtmlScan` — What `scan_html` found, in source order.
* `type SourceRange` — Where a DOM `<style>` text or `style` value is in the HTML.
* `type StylePositions` — The positions of every HTML `<style>` element and every `style` attribute…
* `type ScriptRange` — Where a DOM `<script>` element is in the HTML.
* `type ScriptPositions` — The positions of every HTML `<script>` element (outside `<template>`
* `type LineCol` — A 1-based line and byte column, as `diag.Sources.locate` counts them.
* `HtmlScan scan_html([]const char8 html)` — Scans raw HTML for `<style>` texts and `style` values, in source order.
* `StylePositions locate_styles(^lexbor.Document doc, []const char8 html)` — Correlates a document's `<style>` elements and `style` attributes with…
* `ScriptPositions locate_scripts(^lexbor.Document doc, []const char8 html)` — Correlates a document's HTML `<script>` elements with the raw HTML it was…
* `ScriptRange script_element_range(^ScriptPositions p, lexbor.Node element)` — Where a `<script>` element is in the HTML.
* `void script_positions_free(^ScriptPositions p)` — Frees what `locate_scripts` allocated.
* `SourceRange style_element_range(^StylePositions p, lexbor.Node element)` — Where a `<style>` element's text is in the HTML.
* `SourceRange style_attribute_range(^StylePositions p, lexbor.Node element)` — Where an element's `style` attribute value is in the HTML.
* `void positions_free(^StylePositions p)` — Frees what `locate_styles` allocated.
* `LineCol line_col([]const char8 text, i32 offset)` — The 1-based line and byte column of `offset` in `text` (as…
