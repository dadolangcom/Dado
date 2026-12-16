/* enet's implementation, compiled once: this file defines the IMPL macro
 * before including the header, so the function bodies exist once in the link,
 * and the program's generated C includes enet.h without it.
 *
 * `enet.h` assumes an ambient POSIX feature level it never asks for itself
 * (unlike sokol_time.h, whose own comment names this exact problem and is
 * why sokol_time.c carries the identical guard below): under this project's
 * `-std=c99` build, glibc hides `clock_gettime`/`CLOCK_MONOTONIC`/
 * `struct timespec` and `getaddrinfo`/`struct addrinfo`/`AI_NUMERICHOST`
 * behind `_POSIX_C_SOURCE`, and without it `enet_time_get`/
 * `enet_address_set_host_new`'s DNS path fail to compile at all (undeclared
 * identifiers, incomplete `struct timespec`/`addrinfo`). Defined only on
 * non-Apple/non-Windows for the same reason sokol_time.c scopes it: macOS's
 * libc exposes these unconditionally and Windows has no POSIX feature-test
 * macros to set. */
#if !defined(__APPLE__) && !defined(_WIN32)
#  ifndef _POSIX_C_SOURCE
#    define _POSIX_C_SOURCE 200809L
#  endif
#  ifndef _DEFAULT_SOURCE
#    define _DEFAULT_SOURCE 1
#  endif
#endif

/* IPv4-only, as enet.dado's `foreign "enet.h"` blocks say with
 * `define "ENET_IPV4_ONLY=1"`, and the two must agree: `ENetAddress` is 8 bytes
 * in this mode and 20 dual-stack, and enet.dado restates its layout. That
 * clause reaches the generated C only; this file is compiled as it is, so it
 * defines the macro itself, below. */

/* A web build (wasm32, freestanding) and a `#NONE` build compile every `.c`
 * file of a package they reach, and neither has the C library or the sockets
 * ENet is written on: `enet.h` includes <assert.h>, <stdlib.h> and the socket
 * headers first thing. `enet.dado` declares Dado stubs for those targets, so
 * this translation unit compiles to nothing there. The typedef keeps it from
 * being empty, which ISO C does not allow. */
#if defined(__wasm__) || (defined(__STDC_HOSTED__) && __STDC_HOSTED__ == 0)
typedef int dado_enet_not_built_here;
#else
#define ENET_IPV4_ONLY
#define ENET_IMPLEMENTATION
#include "enet.h"
#endif
