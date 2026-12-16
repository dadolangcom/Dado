/* ct_include.h — CoreText for C, minus the macros that collide with dadoc.
 *
 * MacTypes.h (pulled in by CoreText) defines `nil` as `((void *)0)` for
 * Objective-C. dadoc emits its runtime helpers into every unit after the
 * foreign headers, and one of them has a C parameter named `nil`, so the
 * macro would break every unit of any program that imports this package.
 * Nothing in C needs the macro.
 */
#ifndef VENEER_CT_INCLUDE_H
#define VENEER_CT_INCLUDE_H
#include <CoreText/CoreText.h>
#undef nil
#undef Nil
#endif
