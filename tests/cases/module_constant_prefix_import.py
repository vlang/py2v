"""An import above a computed module value may run code, print or fail, so the value stays a
local of main (a function reading it does not build) instead of being computed before the
import runs."""
import py2v_module_that_does_not_exist

Z = 2
A = Z + 3


def f():
    return A


print(f())
