module main

import os

fn test_optional_index_needs_a_single_dominating_default() {
	root := os.dir(@FILE)
	source := os.join_path(os.temp_dir(), 'optional_index_${os.getpid()}.py')
	defer { os.rm(source) or {} }
	os.write_file(source, 'def valid(n: int | None = None):
    if n is None:
        n = 0
    return n

def reset(n: int | None = None):
    if n is None:
        n = 0
    n = None
    return n

def branch(flag: bool, n: int | None = None):
    if flag:
        if n is None:
            n = 1
    return n

def fractional(n: int | None = None):
    if n is None:
        n = 1.5
    return n

def earlier(n: int | None = None):
    print(n)
    if n is None:
        n = 2
    return n

def supplied_float(n: int | None = None):
    if n is None:
        n = 2
    return n

def caller():
    return supplied_float(1.0)

def later_none_check(n: int | None = None):
    if n is None:
        n = 0
    return n is None

def later_none_in(n: int | None = None):
    if n is None:
        n = 0
    return n in (None,)

def later_none_match(n: int | None = None):
    if n is None:
        n = 0
    match n:
        case None:
            return 1
        case _:
            return n
') or { panic(err) }
	python := $if windows { 'python' } $else { 'python3' }
	mod := run_frontend(python, os.join_path(root, 'frontend', 'ast_dump.py'), source, '', '') or { panic(err) }
	assert mod.body.len == 10
	for stmt in mod.body {
		fn_def := stmt as FunctionDef
		assert fn_def.body.any(it is If && it.int_default == 'n') == (fn_def.name == 'valid')
	}
}
