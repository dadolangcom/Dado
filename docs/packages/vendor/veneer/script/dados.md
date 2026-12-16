<!-- dadoc 1.0.0-rc.10.3 -->
<!-- self-hosted (tools/dadoc) -->
# vendor:veneer/script/dados

package dados_runtime — Veneer's DadoScript runtime (SCRIPTING.md,
"DadoScript"): runs `<script type="text/dados" src="Name.dados">` tags
against the shared DOM layer (dom/), one VM per page.

This file: the registry. A DadoScript class is named at compile time only
(`#script_new(vm, Counter)` takes the class itself; no class is ever looked
up by a string), so a page can only *select among* the classes the
application compiled. The application hands the runtime one function with
an arm per class, and the list of the `src` names it answers to:

    !i64 dados_run(VM vm, string8 src, ^i32 stage):
        if src == "Counter.dados":
            stage^ = STAGE_INIT
            try Counter c = #script_new(vm, Counter) else code:
                fail code
            stage^ = STAGE_READY
            return #script_run(c)
        ...
        fail NOT_REGISTERED

gen/gen_registry.py writes that function (and `dados_names()`) from the
application's `.dados` files, so nobody writes it by hand. The generated
file does not import this package (no cycle with tests whose scripts live
in a subpackage): the application joins the two with `registry(...)`.

The runtime scopes the VM's output and error sinks around the call (a
`using out:, err:` suite reaches the script calls a Dado function makes),
so the generated arms need no sinks of their own.

## Declarations

43 declarations, 29 public.

* `const i32 STAGE_NONE = 0` — What the run function has reached when it answers or fails: `stage^` is…
* `const i32 STAGE_INIT = 1`
* `const i32 STAGE_READY = 2`
* `const i32 NOT_REGISTERED = 1` — What the run function fails with when no arm matches `src`. (A failure in…
* `type RunFn: !i64(VM, []const char8, ^i32)` — The application's class mapping: constructs the class registered for…
* `type Registry` — The application's DadoScript classes: the run function and the `src`
* `void Registry.add(^self, []const char8 name)` — Adds a `src` name the run function answers to.
* `bool Registry.has(self, []const char8 src)` — Whether `src` names a registered class.
* `i64 Registry.count(self)` — How many classes are registered.
* `void Registry.free(^self)` — Frees the name list (the names themselves are the application's).
* `Registry registry(RunFn run, ref [][]const char8 names)` — A registry over `run` answering to `names` (the generated `dados_names()`,…
* `[]const char8 registry_key([]const char8 src)` — The `src` attribute as the registry keys it: as written, without a…
* `const []const char8 CODE_BUDGET = "SCR0104"` — The code for a call stopped by the budget (proposed; not yet in the…
* `const []const char8 CODE_HANDLER = "SCR0105"` — The code for a handler failure outside `init`/`ready` (proposed).
* `type DadosRuntime using seam.Runtime`
* `bool DadosRuntime.claims(^self, ^const seam.ScriptTag t)`
* `void DadosRuntime.begin(^self, ^seam.PageContext page)`
* `void DadosRuntime.run(^self, ^const seam.ScriptTag t)`
* `bool DadosRuntime.frame(^self, f64 now)`
* `f64 DadosRuntime.next_due(^self, f64 now)`
* `void DadosRuntime.end(^self)`
* `void DadosRuntime.begin_task(^self)` — The host calls these around an input event it dispatches through dom…
* `void DadosRuntime.end_task(^self)`
* `ref []char8 DadosRuntime.take_output(^self)` — Everything the page's scripts printed since the last call (the caller…
* `i32 DadosRuntime.scripts_run(self)` — How many scripts `run` called into a VM, how many VMs were made, and…
* `i32 DadosRuntime.vms_made(self)`
* `i32 DadosRuntime.budget_stops(self)`
* `DadosRuntime create(Registry reg)` — A runtime over the application's registry (`begin` makes its VM).
* `const i64 STOP_GRACE_MS = 10` — How long a stopped script has to leave by itself (its `defer`s) before it…
