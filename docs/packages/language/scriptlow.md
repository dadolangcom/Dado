<!-- dadoc 1.0.0-rc.12 -->
<!-- self-hosted (tools/dadoc) -->
# language:scriptlow

`any` is the runtime's 8-byte word, a type of its own that the counting pass knows: these write
the calls that make one and that check one on the way out.

## Declarations

415 declarations, 261 public.

* `bool is_any(^Lower lw, u32 ty)`
* `void source(^Body b, u32 v, u32 ty)` — Notes what the lowered operand `v` was read as, for a place that takes an `any`.
* `u32 spelt(^Lower lw, []const char8 text)` — The number `slow_spell` gives the type spelt `text`, from 1.
* `u32 undefined_any(^Lower lw, ^Body b)`
* `void unset_anys(^Lower lw, ^Body b)` — A local declared with no value is `undefined`, and a zero word would be the number 0.
* `void refuse_any_slots(^Lower lw, ^Body b)` — The task split counts one type alone.
* `u32 any_of(^Lower lw, ^Body b, u32 v)` — The `any` holding `v`; `v` itself when it is one.
* `void any_casts(^Lower lw)` — Refuses a cast to an array or map that QuickJS may pass by converting what is inside.
* `void any_op(^Lower lw, ^Body b, u32 i)` — `dst = a` leaving an `any`, checked (`B_SANY` kind 5); every other verb of `any` is by name.
* `void note_shown(^Lower lw, u32 ci)` — Class `ci` and every class under it may be printed or read by name.
* `void any_shapes(^Lower lw)` — Once every body is lowered: the shape of each class and record that is printed or read by name,…
* `bool declared_async(^Lower lw, u32 d)`
* `bool is_task(^Lower lw, u32 ty)` — Whether a value of type `ty` is a task.
* `u32 call_ty(^Lower lw, u32 fi)` — The script type a call of function `fi` answers.
* `u32 begin_task(^Lower lw, ^Body b, u32 answer)` — The start of a task's body, `answer` what its `return`s give. Answers what the Dado function…
* `void task_done(^Lower lw, ^Body b, u32 v)` — Settles the task with `v`, or with nothing, and leaves. `v` is what `return` gave.
* `void task_reject(^Lower lw, ^Body b, u32 code)`
* `void await_op(^Lower lw, ^Body b, u32 i)` — `dst = await x`.
* `void tasks(^Lower lw, ^scriptir.Stats stats)` — Splits every counted `async` body and writes the dispatch that goes on with a frame.
* `type Body`
* `void Body.free(^self)`
* `ir.Fn take(^Body b)` — The function written, taken out of `b`.
* `u32 new_slot(^Body b, u32 ty, u16 flags)`
* `u32 temp(^Body b, u32 ty)`
* `u32 put(^Body b, u8 op, u8 sub, u32 ty, u32 dst, u32 a, u32 bb = ir.NONE, u32 c = ir.NONE)`
* `void set(^Body b, u32 dst, u32 src)`
* `u32 int_k(^Lower lw, i64 v)`
* `u32 bool_k(^Lower lw, bool v)`
* `u32 text_k(^Lower lw, []const char8 s)` — A `[]const char8` constant.
* `u32 cstr_k(^Lower lw, []const char8 s)`
* `u32 bin(^Lower lw, ^Body b, u8 sub, u32 ty, u32 a, u32 c)` — `dst = a sub b` in a new temp.
* `u32 c_name(^Lower lw, u32 i)` — The name C knows function `i` by: an inner class's `Outer.Inner` has no dot there.
* `u32 ref_to(^Lower lw, ^Body b, u32 i, u8 flags)` — The reference to function `i` of the world.
* `u32 call(^Lower lw, ^Body b, []const char8 name, u32 ty, []u32 args)` — A call of the runtime's `name`, answering `ty` (void: nothing).
* `u32 shim_ret(^Lower lw, []const char8 name)` — The return type and parameter types of the runtime's `name`.
* `u32 shim_param(^Lower lw, []const char8 name, i64 k)`
* `u32 open_if(^Body b, u32 cond)`
* `void operation(^Lower lw, ^Body b, u32 i)` — The one dispatch over the ops of a script function: a family adds its line here.
* `void intrinsic(^Lower lw, ^Body b, u32 i)` — The builtins, by number: a family adds its line here and takes its name out of…
* `[]const char8 intrinsic_name(u8 sub)`
* `void range(^Lower lw, ^Body b, u32 lo, u32 hi)`
* `void constructs(^Lower lw, u32 fi)` — Refuses the blocks and walks of another slice by name, before the slots they make are met.
* `ir.Fn function(^Lower lw, u32 fi)` — Script function `fi` as a Dado one.
* `void give_back(^Lower lw, ^Body b, u32 v)` — Leaves the function with `v`, or with nothing, through whatever cleanups are in force.
* `void return_op(^Lower lw, ^Body b, u32 i)`
* `void set_op(^Lower lw, ^Body b, u32 i)`
* `bool paired(u32 ty)` — A scalar answer and its status travel together, in two registers.
* `u32 zero_k(^Lower lw, u32 ty)`
* `void answer_pair(^Body b, u32 value, u32 code)`
* `void leave(^Lower lw, ^Body b, u32 code)` — Leaves the function with the failure whose code is `code`.
* `void leave_function(^Lower lw, ^Body b, u32 code)`
* `type Mark` — A frame a trace keeps: written `up` levels above this one, and only as a failure passes.
* `u32 call_script(^Lower lw, ^Body b, u32 t, i64 frames, []u32 args, []Mark marks)` — Calls script function `t`, `frames` engine frames above this one, and passes its failure on,…
* `u32 pair_of(^Lower lw, u32 ret)`
* `u32 invoke(^Lower lw, ^Body b, u32 t, []u32 args, i64 between = 0)` — A method call from a statement: the caller's frame, then the call.
* `u32 zeroed(^Lower lw, ^Body b, u32 ty)` — A temp that holds nothing yet, for an answer that one of several branches gives.
* `void method_call(^Lower lw, ^Body b, u32 i, u32 t)` — Every method a call to function `t` on a receiver of class `cls` may run, by the object's class.
* `void script_call(^Lower lw, ^Body b, u32 i)` — A call by name: a script method, on its receiver's class.
* `const i64 ELEM_REF = 0` — The runtime's element and key kinds.
* `const i64 ELEM_ANY = 1`
* `const i64 VAL_ANY = 0`
* `const i64 ELEM_INT = 2`
* `const i64 ELEM_FLOAT = 3`
* `const i64 ELEM_BOOL = 4`
* `const i64 KEY_STR = 0`
* `const i64 KEY_INT = 1`
* `const i64 VAL_WORD = 1`
* `const i64 VAL_REF = 2`
* `const i64 F_INDEX = 0` — The words of a container's failure, as `slow_raise_run` and `slow_raise_str` number them.
* `const i64 F_INSERT = 1`
* `const i64 F_WINDOW = 2`
* `const i64 F_POP = 3`
* `const i64 F_POP_FRONT = 4`
* `const i64 F_FRONT = 5`
* `const i64 F_BACK = 6`
* `const i64 F_FIND = 7`
* `const i64 F_FIND_LAST = 8`
* `const i64 F_NEGATIVE = 9`
* `const i64 F_HUGE = 10`
* `const i64 F_KEY_INT = 11`
* `const i64 F_KEY_STR = 12`
* `const i64 F_TEXT_FIND = 13`
* `const i64 F_TEXT_LAST = 14`
* `const i64 F_REPEAT = 15`
* `const i64 F_TO_INT = 16`
* `const i64 F_TO_RANGE = 17`
* `const i64 F_TO_FLOAT = 18`
* `const i64 F_NOT_FOUND_IF = 19`
* `u8 kind_of(^Lower lw, u32 ty)` — 1 an array, 2 a map, 3 a string, 0 none of them.
* `u32 elem_of(^Lower lw, u32 ty)`
* `u32 value_of(^Lower lw, u32 ty)`
* `bool held_ref(^Lower lw, u32 ty)` — Whether an element or a map's value of type `ty` is a reference: a record is held as the…
* `bool is_container(^Lower lw, u32 ty)` — An array or a map of types compiled here.
* `i64 elem_kind(^Lower lw, u32 ty)`
* `u32 to_word(^Lower lw, ^Body b, u32 ty, u32 v)` — The word that holds scalar `v` of type `ty`.
* `u32 from_word(^Lower lw, ^Body b, u32 ty, u32 w)`
* `u32 moved_word(^Lower lw, ^Body b, u32 ty, u32 w)` — A word taken out of an array, whose count it brings.
* `u32 vm1(^Lower lw, ^Body b, []const char8 name, u32 ty, u32 x)` — A call of the shim over the VM, its answer of type `ty`.
* `u32 vm2(^Lower lw, ^Body b, []const char8 name, u32 ty, u32 x, u32 y)`
* `u32 vm3(^Lower lw, ^Body b, []const char8 name, u32 ty, u32 x, u32 y, u32 z)`
* `void fault_if(^Lower lw, ^Body b, u32 bad, i64 which, u32 x, u32 y, u32 n)` — Raises the failure `which` of this frame if `bad`.
* `void fault_text_if(^Lower lw, ^Body b, u32 bad, i64 which, u32 s)`
* `u32 not_(^Lower lw, ^Body b, u32 x)`
* `void check_at(^Lower lw, ^Body b, u32 c, u32 i)` — Faults unless `i` is a position of array `c`.
* `u32 new_array(^Lower lw, ^Body b, u32 el, u32 cap)`
* `u32 key_kind(^Lower lw, u32 ty)`
* `u32 val_kind(^Lower lw, u32 ty)`
* `u32 new_empty(^Lower lw, ^Body b, u32 ty)` — An empty array or map of type `ty`.
* `void push_value(^Lower lw, ^Body b, u32 arr, u32 el, u32 v)`
* `void map_store(^Lower lw, ^Body b, u32 ty, u32 m, u32 k, u32 v)`
* `void array_literal(^Lower lw, ^Body b, u32 i)` — `[a, b]`.
* `void map_literal(^Lower lw, ^Body b, u32 i)` — `{k: v}`.
* `u32 element(^Lower lw, ^Body b, u32 el, u32 c, u32 at)` — Element `at` of array `c`, which is known to be inside it.
* `u32 entry_value(^Lower lw, ^Body b, u32 vt, u32 m, u32 e)` — The value of map `m`'s entry `e`.
* `u32 find_entry(^Lower lw, ^Body b, u32 ty, u32 m, u32 k)`
* `void index_read(^Lower lw, ^Body b, u32 i)` — `c[i]`.
* `void index_store(^Lower lw, ^Body b, u32 i)` — `c[i] = v`.
* `void slice_op(^Lower lw, ^Body b, u32 i)` — `c[lo..<hi]`: args are `c, lo, hi, mode (1 `..=`, 2 no `hi`), is a string`.
* `[]const char8 spelling(^Lower lw, u32 ty)` — The type spelt for `slow_show`, or "" when its text is not made here.
* `bool may_fault(^Lower lw, ^ir.Fn f, u32 k)` — Whether builtin `k` of `f` may raise.
* `u32 box_of(^Lower lw, ^Body b, u32 ty, u32 v)` — A new cell holding record `v`.
* `u32 box_read(^Lower lw, ^Body b, u32 ty, u32 box)` — A copy of the record cell `box` holds.
* `void alias_box(^Lower lw, ^Body b, u32 s, u32 box)` — Makes old slot `s` name the record in cell `box`, so that a store through it reaches the cell.
* `void answer_box(^Lower lw, ^Body b, u32 p, u32 ty, u32 box)` — Answers an element's cell to old place `p`: a temporary names the element itself, so that…
* `[]const char8 run_of(^Lower lw, u32 el)` — The suffix of the shim that copies an array of `el`, or "".
* `u32 answered(^Lower lw, ^Body b, u32 rt, u32 v)` — The script's value of a Dado answer of type `rt`, or ir.NONE.
* `void dado_call(^Lower lw, ^Body b, u32 i)` — `d = f(args)` of Dado function `f`.
* `void narrow(^Lower lw, ^Body b, u32 i)` — `dst = v` narrowed to a Dado parameter's type, a loss reported.
* `bool is_enum(^Lower lw, u32 ty)`
* `u32 enum_const(^Lower lw, ^Body b, u32 x)` — The string constant operand `x` of an enum's type stands for.
* `u32 zero_string(^Lower lw, ^Body b, u32 ty)` — What a string slot of type `ty` starts as: "", or an enum's zero.
* `void dado_enum(^Lower lw, ^Body b, u32 i, bool of)` — `Dir(n)` and `int(d)` of a Dado enum: args are the enum's declaration and the value.
* `u32 typed(^Lower lw, ^Body b, u32 ty, u32 v)` — A constant number of a Dado enum that is no member (`Dir(9)`) comes as an `int` with no type…
* `bool is_error(^Lower lw, u32 ty)`
* `bool is_location(^Lower lw, u32 ty)`
* `bool traces_early(^check.World w)` — Whether an `Error`'s trace can be fixed while its callers still run, by a read or a raise of…
* `bool make_location(^Lower lw, ^Body b, u32 i)` — `Location` made of constants.
* `bool make_error(^Lower lw, ^Body b, u32 i)`
* `bool property(^Lower lw, ^Body b, u32 i)` — A property of an `Error` or a `Location`.
* `bool function_method(^Lower lw, ^Body b, u32 i, []const char8 m, u32 ty)` — Whether `m` with a function argument was taken here.
* `type Named` — What the host's verbs name.
* `bool in_script_pkg(^Lower lw, i64 i)`
* `[]const char8 hrun_name(^Lower lw, i64 k)`
* `Body stub(^Lower lw, []const char8 name)` — A new body for the runtime's `name`, keeping its parameters.
* `const u32 ANY_SLOT = 0x80000000` — The counting pass over function `fi`, its `rt_retain` and `rt_release` then the VM's.
* `void install(^Lower lw, u32 fi, ^ir.Fn made)` — Puts `made` in function `fi`'s place, leaving `made` empty.
* `[]const char8 lower(^check.World w, ^i64 failing_fns = nil)` — Lowers every script function of `w` and points its host at the runtime. Answers "" or every…
* `i64 hrun_of(^Lower lw, []const char8 name)` — The helper a call's name asks for, or -1.
* `[]const char8 hrun_refusal(^Lower lw, i64 k)` — Why helper `k` cannot be written here, or "".
* `ir.Fn hrun_body(^Lower lw, u32 fi, i64 k)` — Writes helper `k` as function `fi`, which answers a failure's code whether or not it was tried:
* `ir.Fn hrun_untried(^Lower lw, u32 fi, u32 inner, i64 k)` — What a call not under `try` runs: helper `inner`, and the end of the program if it fails.
* `void roots(^ir.Fn f, u32 i, ^ref []u32 out)` — The slots op `i` names.
* `void body_range(^Lower lw, u32 fi, ^u32 lo, ^u32 hi)` — The ops of function `fi`'s own body, in the IR that holds it.
* `u32 cell_class(^Lower lw, u32 ty)` — The class of a cell holding a value of script type `ty`.
* `u32 add_fn(^Lower lw, u32 like, []const char8 name, u32 ty, Info x)` — A new, empty function of the world beside function `like`, with its `Info`.
* `void lambdas(^Lower lw)` — Makes a function and a class for every lambda and every method read as a value.
* `u32 cell_read(^Lower lw, ^Body b, u32 s)` — The value of the captured slot `s`, read from its cell.
* `void cell_write(^Lower lw, ^Body b, u32 s, u32 v)`
* `bool boxed(^Body b, u32 s)`
* `void open_cells(^Lower lw, ^Body b, u32 host, u32 own_lo, u32 own_hi)` — Gives every captured local of the function written its cell: its own made now, or at the head…
* `void turn_cells(^Lower lw, ^Body b, u32 h)` — At the head of loop `h`'s body.
* `void make_lambda(^Lower lw, ^Body b, u32 i)` — The lambda whose head is op `i` of the body being written.
* `void method_value(^Lower lw, ^Body b, u32 i)` — `recv.name` as a value: the method is the one the receiver's class has now.
* `u32 apply_value(^Lower lw, ^Body b, u32 ty, []u32 args, i64 between = 0)` — Calls the function value `args[0]` of type `ty` with the rest of `args`. Answers the answer, or…
* `void call_value(^Lower lw, ^Body b, u32 i)` — `f(args)` of a function value.
* `ir.Fn lambda_function(^Lower lw, u32 fi)` — The Dado function of lambda or bound method `fi`: `(vm, depth, closure, parameters…)`.
* `type Cast: (u32 fi, u32 node, bool array)` — A class as lowered: its number (preorder, so a class's subclasses follow it) and record.
* `type CellSpell: (u32 cls, u32 k, []const char8 names)` — A class an `any` may meet, the number of the type it is spelt as, and its fields' names.
* `type CellRecord: (u32 cls, u32 ty)` — A record's cell class that entered an `any`.
* `type Asked: (u32 fi, u32 node, []const char8 name, bool member)` — A name asked of an `any`, by `.name` or not.
* `type Class`
* `void Class.free(^self)`
* `type Info` — A script function.
* `void Info.free(^self)`
* `type Lower`
* `void Lower.free(^self)`
* `[]const char8 full_name(^Lower lw, u32 ci, u32 m)` — `pkg.Class.method`, as a trace names a function.
* `bool refused_any(^Lower lw)`
* `void refuse(^Lower lw, u32 fi, u32 node, []const char8 what)`
* `u32 statement(^Lower lw, u32 file, u32 n)`
* `u32 class_of_ty(^Lower lw, u32 ty)`
* `bool is_string(^Lower lw, u32 ty)` — An enum is held as its name, so it is a string to what runs.
* `bool is_int(u32 ty)`
* `bool is_float(u32 ty)`
* `bool is_ref(^Lower lw, u32 ty)` — Whether a value of script type `ty` is a counted reference: a `u32` in the heap.
* `u32 low_ty(^Lower lw, u32 ty)` — The lowered type of a script type, or NONE when none is compiled yet.
* `u32 bytes_of(^Lower lw, u32 ty)`
* `u32 shim(^Lower lw, []const char8 name)` — The function of the runtime shim the driver added, by its name.
* `void refuse_plain(^Lower lw, []const char8 what)`
* `bool descends(^Lower lw, u32 b, u32 a)` — Whether class `b` is `a` or descends from it.
* `i64 callee(^Lower lw, ^ir.Fn f, u32 r)` — The script function a call in `f` names, or -1.
* `i64 target(^Lower lw, u32 fi, ^ir.Fn f, u32 k)` — The method call `k` of script function `fi` names, or -1. `recv.m()` names `m` alone: the…
* `bool empty_super(^Lower lw, ^ir.Fn f, u32 k)` — A `super()` with no `init` anywhere above it, which runs nothing.
* `i64 method_fn(^Lower lw, u32 ci, u32 sym)` — The method class `ci` runs for the name `sym`, as a function, or -1.
* `i64 init_fn(^Lower lw, u32 ci)`
* `u32 operand_ty(^Lower lw, ^ir.Fn f, u32 x)` — The script type of operand `x`.
* `bool nonzero(^Lower lw, u32 x)` — A constant integer that is not 0.
* `void math_op(^Lower lw, ^Body b, u32 i)` — The intrinsic stays where C's answer is JavaScript's: integers, and libm's functions QuickJS…
* `void value_method(^Lower lw, ^Body b, u32 i)` — `c.m(args…)`.
* `u32 field(^Lower lw, ^Body b, u32 ci, u32 obj, u32 k)` — `p^.field` of the object `obj` of class `ci`.
* `void moved(^Lower lw, ^Body b, u32 ci, u32 obj, u32 k)` — The counting pass may move a reference into the field, and then nothing lists it as a cycle's…
* `ref []Mark unseen(^Lower lw, ^Body b, i64 base, i64 count)` — The caller's frame, then `count` frames a trace does not show.
* `u32 construct(^Lower lw, ^Body b, u32 ci, []u32 args)` — Constructs a `ci` with `init`'s arguments, the frames QuickJS would have recorded in place.
* `void new_object(^Lower lw, ^Body b, u32 i)`
* `u32 binary(^Lower lw, ^Body b, u8 sub, u32 ty, u32 old_a, u32 x, u32 y)`
* `u32 convert(^Lower lw, ^Body b, u8 sub, u32 ty, u32 old_a, u32 x)`
* `void guard(^Lower lw, ^Body b, u32 bad, []const char8 message)` — A fault raised by this frame unless `ok`.
* `void unary_op(^Lower lw, ^Body b, u32 i)`
* `void binary_op(^Lower lw, ^Body b, u32 i)`
* `void convert_op(^Lower lw, ^Body b, u32 i)`
* `bool no_place(^Body b, u32 p)`
* `type Reach` — Where the first `count` steps of old place `p` lead: the new place, and when it lies in a heap…
* `u32 read_path(^Lower lw, ^Body b, u32 p, u32 count)` — The first `count` steps of old place `p`, read.
* `u32 read(^Lower lw, ^Body b, u32 x)` — The new operand holding old operand `x`.
* `void write(^Lower lw, ^Body b, u32 p, u32 v)` — Writes new operand `v` into old place `p`.
* `void raise(^Lower lw, ^Body b, u8 sub, u32 x)` — `fail x`.
* `bool make_assert(^Lower lw, ^Body b, u32 i)`
* `type Snap: (u32 at, u32 user, u32 k, u32 s, u32 x, u32 old)` — Operand `k` of op `user`, read into old slot `s` before op `at`.
* `void snapshots(^Lower lw, ^Body b, u32 lo, u32 hi)` — The operands of `f` that are read early, with a new slot for each.
* `void snap_before(^Lower lw, ^Body b, u32 i)` — Reads what is due before op `i`.
* `void snap_use(^Body b, u32 i, bool early)` — Names the early reads in op `i`'s arguments, or puts back what was there.
* `u32 const_str(^Lower lw, ^Body b, []const char8 s)` — An owned reference to the string literal `s`, which the VM holds once.
* `u32 to_string(^Lower lw, ^Body b, u32 ty, u32 v)`
* `bool joins_int(^Lower lw, ^ir.Fn f, u32 i)` — Whether op `i` writes an int out only for op `i + 1` to join it to a string.
* `void join_int(^Lower lw, ^Body b, u32 i)` — `s + string(n)` as one string made once.
* `void print(^Lower lw, ^Body b, []u32 args, bool line)`
* `[]const char8 site_text(^Lower lw, ^Body b)`
* `u32 here_k(^Lower lw, ^Body b)` — The running statement as a trace's frame; nil where the function is not shown.
* `u32 nil_k(^Lower lw)`
* `void site(^Lower lw, ^Body b, i64 up, u32 text)`
* `type Exit` — A `break` or `continue` that left a guarded block, to be made again after its cleanup.
* `type Handler` — What a failure or a jump meets on its way out, innermost last.
* `const u8 H_TRY = 1`
* `const u8 H_GUARD = 2`
* `const u8 H_CLEANUP = 3` — A cleanup: run while a failure leaves, its own failures are dropped.
* `bool deferred(^ir.Fn f, u32 i)` — Whether the lambda of op `i` is a `defer`'s, compiled where its scope is left.
* `bool handled(^Lower lw, ^Body b, u32 code)` — Sends a failure of status `code` to what handles it here; false: it leaves the function.
* `void jump(^Lower lw, ^Body b, u32 i)` — `break` and `continue`: the depth counts the old ops, and ours may hold more.
* `bool leaving(^Lower lw, ^Body b, u32 v, u32 ty)` — Answers true when a `return` of `v`, of lowered type `ty`, goes by way of a cleanup, which…
* `void guarded(^Lower lw, ^Body b, u32 i)` — `O_BLOCK` 3: the rest of a scope with a cleanup.
* `u32 tried(^Lower lw, ^Body b, u32 i)` — `O_BLOCK` 4 and the 5 after it: a call, and what runs if it fails. Answers the ops taken.
* `bool is_union(^Lower lw, u32 ty)` — A script's union is held as a record: its tag, then a slot for each member, one of them live.
* `bool is_record(^Lower lw, u32 ty)`
* `u32 record_ty(^Lower lw, u32 ty)` — The record's lowered type, or NONE when a slot has none.
* `u32 slot_of(^Lower lw, u32 ty, u32 k)`
* `u32 slot_count(^Lower lw, u32 ty)`
* `u32 align_of(^Lower lw, u32 ty)`
* `u32 offset_of(^Lower lw, u32 ty, u32 k)` — Where slot `k` of record `ty` lies, as C lays the struct out.
* `u32 size_of(^Lower lw, u32 ty)`
* `void ref_leaves(^Lower lw, u32 ty, u32 base, ^ref []u32 offs, ^ref []u32 tys)` — The offsets, from `base`, of the references a value of `ty` holds, and their script types.
* `void listed(^Lower lw, ^Body b, u32 ty, u32 obj, u32 at)` — After `v` of type `ty` was stored at `at` in object `obj`: what may have moved there is listed.
* `void union_op(^Lower lw, ^Body b, u32 i)` — Making a union of a member, asking its tag, and reading a member.
* `void unreachable_op(^Lower lw, ^Body b, u32 i)` — The `else` a `switch` naming every member has: nothing reaches it.
* `u32 const_record(^Lower lw, ^Body b, u32 k, u32 ty)` — A record written as constant `k`, or its zero.
* `u32 made(^Lower lw, ^Body b, u32 lt, []u32 parts)`
* `void make_record(^Lower lw, ^Body b, u32 i)` — A tuple or a record literal.
* `void fill_record(^Lower lw, ^Body b, u32 ci, u32 obj, u32 k)` — The strings a new object's record field holds are "", not nil.
* `u32 record_string(^Lower lw, ^Body b, u32 ty, u32 v)` — `[a, b]` where every slot has one type, else `(a, b)`, as QuickJS writes them.
* `void erase_names(^Lower lw)` — A script's `type Hp: int` is an `int` to everything that runs.
* `void walk(^Lower lw, ^Body b, u32 i, u32 end)` — The walk headed by op `i`, whose body ends at `end`.
* `void end_walks(^Lower lw, ^Body b, i64 from, i64 to)` — Ends the map walks numbered `from..<to`, the innermost first: those a way out leaves.
