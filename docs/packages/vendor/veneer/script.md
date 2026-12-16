<!-- dadoc 1.0.0-rc.10.3 -->
<!-- self-hosted (tools/dadoc) -->
# vendor:veneer/script

package script — the seam between the page host (live/) and the script
runtimes (script/js, script/dados). SCRIPTING.md is the contract.

The host scans the document's <script> elements, decides the processing
order (SCRIPTING.md "Processing model"), and hands each tag to the runtime
that claims it. Both runtimes work on the shared DOM layer (dom/); lifecycle
events (DOMContentLoaded, load) are DOM events the host dispatches through
dom, so listeners from both languages see them.

## Declarations

7 declarations, 7 public.

* `enum i32 ScriptKind`
* `type ScriptTag` — One <script> element, as the host found it.
* `type PageContext` — What a runtime needs from the page.
* `const f64 DEFAULT_TASK_BUDGET_MS = 50.0`
* `const i64 DEFAULT_MEMORY_LIMIT = 67108864`
* `const i64 DEFAULT_STACK_LIMIT = 1048576`
* `trait Runtime` — A script runtime. The host calls `begin` once per page, then `run` for each…
