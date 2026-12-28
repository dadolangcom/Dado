# Compiled DadoScript (experimental)

DadoScript normally runs on QuickJS-ng. The compiled engine instead builds a program's scripts
into the program as C. It is an experiment: off unless asked for, and there to collect data.

## The switch

    DADO_ENGINE=compiled dado run .          # build, run and test
    dadoc --engine=compiled ... -o prog .    # the compiler by itself

A program is compiled whole or not at all. When it uses something the engine does not take, the
build says so once and runs every script on QuickJS, as without the switch:

    scripts run on QuickJS: Game.dados:12:5 in main.Game.tick: `await` (and 2 more in the log)

`DADO_ENGINE_STRICT=1` makes that line an error. Web builds, Windows, mods, reload builds,
JavaScript and programs that use threads always run on QuickJS.

Two differences are known when the switch is on. Recursion stops at 4000 calls, where QuickJS
stops near 1258. A full script heap ends the program instead of raising an error.

## The log

A build with the switch on appends one JSON line to `dados-log.jsonl` in the build directory: what
was chosen, every reason for a fallback, sizes and times. It holds names, places, counts and
times, never script text or values, and nothing is sent anywhere.

`DADO_SCRIPT_LOG=FILE` writes to that file instead. `DADO_SCRIPT_LOG=off` turns the log off.
