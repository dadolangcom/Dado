<!-- dadoc 1.0.0-rc.10.3 -->
<!-- self-hosted (tools/dadoc) -->
# vendor:veneer/script/js/qjs

package qjs — a direct binding of the QuickJS-ng C API (the fork Dado ships,
v0.17.0 + Dado's patch series), for running *page* JavaScript: arbitrary
script text, ES modules from host-provided files, host functions, the job
queue, limits and the interrupt hook. Used by script/js (package js_runtime).

**One engine library, two kinds of runtime.** The archive is the one
`dado` builds for DadoScript (under the `qjs_cache` that `dado where` prints),
keyed by the program's own triple, compiler and sanitizer flags. This
package asks for it the way DadoScript does: it reaches `core:script`
(`new_runtime` calls `script.live_handles`), so the program's manifest gets
the `engine quickjs` line and the driver puts the archive's directory on the
include path and the archive on the link line. No `link` clause, no flags.
A program that also runs DadoScript links the same archive once, and each
side makes its own JSRuntime (QuickJS-ng keeps no process-global state that
two runtimes share).

**The types are core:script's.** `core:script` restates quickjs.h's types
(JSRuntime, JSContext, JSValue, …) in its own foreign block, and Dado refuses
a second Dado name for one C type (ERR1003) in a program that holds both. So
this package names `script.JSValue` & co. and declares only functions and
constants: a program may hold DadoScript and page JavaScript together.

Every line restates `quickjs.h`; the emitted C checks each signature with
`_Generic` and each transparent struct's layout. `static inline` helpers of
the header (JS_NewInt32, JS_NewBool, JS_NewFloat64) are callable from the
emitted C like any function. Macros (JS_UNDEFINED, JS_IsException, …) are
rewritten below as Dado functions over `script.JSValue`'s tag.

## Declarations

105 declarations, 101 public.

* `const i32 JS_TAG_BIG_INT`
* `const i32 JS_TAG_SYMBOL`
* `const i32 JS_TAG_STRING`
* `const i32 JS_TAG_STRING_ROPE`
* `const i32 JS_TAG_OBJECT`
* `const i32 JS_TAG_INT`
* `const i32 JS_TAG_BOOL`
* `const i32 JS_TAG_NULL`
* `const i32 JS_TAG_UNDEFINED`
* `const i32 JS_TAG_EXCEPTION`
* `const i32 JS_TAG_FLOAT64`
* `const i32 JS_EVAL_TYPE_GLOBAL`
* `const i32 JS_EVAL_TYPE_MODULE`
* `const i32 JS_EVAL_FLAG_STRICT`
* `const i32 JS_EVAL_FLAG_COMPILE_ONLY`
* `^script.JSRuntime JS_NewRuntime()`
* `void JS_FreeRuntime(^script.JSRuntime rt)`
* `void JS_SetMemoryLimit(^script.JSRuntime rt, #c.size_t limit)`
* `void JS_SetMaxStackSize(^script.JSRuntime rt, #c.size_t stack_size)`
* `void JS_UpdateStackTop(^script.JSRuntime rt)` — Re-reads the C stack's top for the stack limit: called on each entry…
* `void JS_SetInterruptHandler(^script.JSRuntime rt, i32(^script.JSRuntime, rawptr) cb, rawptr opaque)` — The hook the engine calls at its polls; a nonzero answer interrupts the…
* `void JS_RunGC(^script.JSRuntime rt)`
* `^script.JSContext JS_NewContext(^script.JSRuntime rt)`
* `void JS_FreeContext(^script.JSContext ctx)`
* `void JS_SetContextOpaque(^script.JSContext ctx, rawptr opaque)`
* `rawptr JS_GetContextOpaque(^script.JSContext ctx)`
* `^script.JSRuntime JS_GetRuntime(^script.JSContext ctx)`
* `script.JSValue JS_Eval(^script.JSContext ctx, cstring input, #c.size_t input_len, cstring filename, i32 eval_flags)`
* `script.JSValue JS_EvalFunction(^script.JSContext ctx, script.JSValue fun_obj)`
* `i32 JS_ExecutePendingJob(^script.JSRuntime rt, ^^script.JSContext pctx)`
* `bool JS_IsJobPending(^script.JSRuntime rt)`
* `void JS_SetHostPromiseRejectionTracker(^script.JSRuntime rt, void(^script.JSContext, script.JSValue, script.JSValue, bool, rawptr) cb, rawptr opaque)` — `is_handled` false: a promise was rejected with no handler; true: a…
* `script.JSPromiseStateEnum JS_PromiseState(^script.JSContext ctx, script.JSValue promise)`
* `script.JSValue JS_PromiseResult(^script.JSContext ctx, script.JSValue promise)`
* `void JS_SetModuleLoaderFunc(^script.JSRuntime rt, (^#c.char)(^script.JSContext, cstring, cstring, rawptr) module_normalize, (^script.JSModuleDef)(^script.JSContext, cstring, rawptr) module_loader, rawptr opaque)`
* `^#c.char js_strndup(^script.JSContext ctx, cstring s, #c.size_t n)`
* `script.JSValue JS_GetGlobalObject(^script.JSContext ctx)`
* `script.JSValue JS_NewObject(^script.JSContext ctx)`
* `script.JSValue JS_NewArray(^script.JSContext ctx)`
* `i32 JS_SetPropertyUint32(^script.JSContext ctx, script.JSValue this_obj, u32 idx, script.JSValue val)`
* `script.JSValue JS_GetPropertyUint32(^script.JSContext ctx, script.JSValue this_obj, u32 idx)`
* `script.JSValue JS_GetPropertyStr(^script.JSContext ctx, script.JSValue this_obj, cstring prop)`
* `i32 JS_SetPropertyStr(^script.JSContext ctx, script.JSValue this_obj, cstring prop, script.JSValue val)`
* `script.JSValue JS_NewCFunction2(^script.JSContext ctx, script.JSValue(^script.JSContext, script.JSValue, i32, ^script.JSValue) func, cstring name, i32 length, script.JSCFunctionEnum cproto, i32 magic)`
* `script.JSValue JS_Call(^script.JSContext ctx, script.JSValue func_obj, script.JSValue this_obj, i32 argc, ^script.JSValue argv)`
* `bool JS_IsFunction(^script.JSContext ctx, script.JSValue val)`
* `script.JSValue JS_GetException(^script.JSContext ctx)`
* `bool JS_HasException(^script.JSContext ctx)`
* `script.JSValue JS_Throw(^script.JSContext ctx, script.JSValue obj)`
* `bool JS_IsError(script.JSValue val)`
* `bool JS_IsUncatchableError(script.JSValue val)`
* `void JS_SetUncatchableError(^script.JSContext ctx, script.JSValue val)`
* `script.JSValue JS_ThrowInternalError(^script.JSContext ctx, cstring fmt, ...)`
* `script.JSValue JS_LoadModule(^script.JSContext ctx, cstring basename, cstring filename)`
* `i32 JS_ToBool(^script.JSContext ctx, script.JSValue val)`
* `script.JSValue JS_ThrowTypeError(^script.JSContext ctx, cstring fmt, ...)`
* `script.JSValue JS_ThrowReferenceError(^script.JSContext ctx, cstring fmt, ...)`
* `void JS_FreeValue(^script.JSContext ctx, script.JSValue v)`
* `script.JSValue JS_DupValue(^script.JSContext ctx, script.JSValue v)`
* `script.JSValue JS_NewBool(^script.JSContext ctx, bool val)`
* `script.JSValue JS_NewInt32(^script.JSContext ctx, i32 val)`
* `script.JSValue JS_NewFloat64(^script.JSContext ctx, f64 val)`
* `script.JSValue JS_NewStringLen(^script.JSContext ctx, cstring str1, #c.size_t len1)`
* `i32 JS_ToInt32(^script.JSContext ctx, ^i32 pres, script.JSValue val)`
* `i32 JS_ToFloat64(^script.JSContext ctx, ^f64 pres, script.JSValue val)`
* `^const #c.char JS_ToCStringLen2(^script.JSContext ctx, ^#c.size_t plen, script.JSValue val1, bool cesu8)`
* `^u8 JS_GetArrayBuffer(^script.JSContext ctx, ^#c.size_t psize, script.JSValue obj)` — An ArrayBuffer's bytes (NULL, with an exception pending, when `obj`
* `script.JSValue JS_NewArrayBufferCopy(^script.JSContext ctx, ^const u8 buf, #c.size_t len)`
* `void JS_FreeCString(^script.JSContext ctx, ^const #c.char ptr)`
* `^script.JSRuntime new_runtime()` — A new runtime (JS_NewRuntime). Reaching `core:script` here is what makes…
* `script.JSValue undefined()` — JS_UNDEFINED.
* `script.JSValue null_value()` — JS_NULL.
* `script.JSValue exception()` — JS_EXCEPTION: what a host function answers after throwing.
* `bool is_exception(script.JSValue v)` — JS_IsException.
* `bool is_undefined(script.JSValue v)` — JS_IsUndefined.
* `bool is_null(script.JSValue v)` — JS_IsNull.
* `bool is_object(script.JSValue v)` — JS_IsObject.
* `^script.JSModuleDef module_def(script.JSValue v)`
* `script.JSValue arg(i32 argc, ^script.JSValue argv, i32 i)`
* `ref []char8 to_text(^script.JSContext ctx, script.JSValue v)` — `v` converted to a string (ToString) and copied into Dado memory (the current…
* `script.JSValue new_string(^script.JSContext ctx, []const char8 s)` — A JS string holding `s` (UTF-8).
* `i32 to_i32(^script.JSContext ctx, script.JSValue v)` — The integer value of `v` (ToInt32); 0 when it threw.
* `f64 to_f64(^script.JSContext ctx, script.JSValue v)` — The number value of `v` (ToNumber); 0 when it threw.
* `void put_function(^script.JSContext ctx, script.JSValue obj, cstring name, script.JSValue(^script.JSContext, script.JSValue, i32, ^script.JSValue) f, i32 arity)` — Sets `obj[name] = fn` for a host function written in Dado. `fn` is owned by…
* `script.JSValue eval(^script.JSContext ctx, []const char8 src, []const char8 filename, i32 flags)` — Evaluates `src` (copied, NUL-terminated as JS_Eval requires) under…
* `type Thrown` — What was thrown, taken from the context (the exception is consumed).
* `Thrown take_exception(^script.JSContext ctx)` — Takes the pending exception and describes it.
* `Thrown describe(^script.JSContext ctx, script.JSValue ex)` — Describes a thrown value (or a promise's rejection reason); `ex` is not freed.
* `type Frame` — One stack frame's place.
* `Frame first_frame_not([]const char8 stack, []const char8 skip)` — The place of the first frame of a QuickJS-ng stack whose file is not…
* `Frame first_frame([]const char8 stack)` — The first frame of a stack.
* `i32 small_int([]const char8 s)` — A non-negative decimal (0 when it is not one).
* `i32 run_jobs(^script.JSRuntime rt, ^ref []Thrown errors)` — Runs every pending job (promise reactions: the microtask queue). Answers…
* `void free_thrown(^Thrown t)` — Frees what a Thrown holds.
* `script.JSValue int_value(^script.JSContext ctx, i64 n)` — A JS number for an integer: an int32 when it fits (so `Map` keys and `===`
* `i64 to_i64(^script.JSContext ctx, script.JSValue v)` — The integer value of `v` (ToNumber, truncated); 0 when it threw.
* `bool to_bool(^script.JSContext ctx, script.JSValue v)` — ToBoolean(`v`).
* `script.JSValue throw_type_error(^script.JSContext ctx, []const char8 text)` — Throws a TypeError whose message is `text` (copied); answers JS_EXCEPTION.
* `script.JSValue throw_reference_error(^script.JSContext ctx, []const char8 text)` — Throws a ReferenceError whose message is `text` (copied).
* `[]u8 array_buffer(^script.JSContext ctx, script.JSValue v)` — The bytes of ArrayBuffer `v` as a view (valid while the buffer lives and…
* `script.JSValue new_array_buffer(^script.JSContext ctx, []u8 bytes)` — A new ArrayBuffer holding a copy of `bytes`.
