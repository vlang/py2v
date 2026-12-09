module main

import pyrt

fn grow(mut values []int) {
	values << 9
}

fn bump_py(mut table map[string]int, key string) ! {
	table[py2v_map_key_checked1(table, key)!] += 1
}

fn py2v_map_key_checked1[K, V](m map[K]V, key K) !K {
	if key !in m { return pyrt.key_error(pyrt.box(key)) }
	return key
}

@[noreturn]
fn py2v_integer_overflow1(site string, operation string) {
	flush_stdout()
	eprintln('py2v_integer_overflow: ${site}: ${operation} exceeds the V int range')
	exit(1)
}

@[inline]
fn py2v_integer_mul1(a int, b int, site string, operation string) int {
	max := int(9223372036854775807)
	min := -max - 1
	if (a > 0 && ((b > 0 && a > max / b) || b < min / a)) || (a < 0 && ((b > 0 && a < min / b) || (b < 0 && a < max / b))) {
		py2v_integer_overflow1(site, operation)
	}
	return a * b
}

fn py2v_map_key1[K, V](m map[K]V, key K) K {
	if key !in m { pyrt.fail(pyrt.key_error(pyrt.box(key))) }
	return key
}

fn py2v_entry1() ! {
	mut counts := map[string]int{
		'a': 1
	}
	mut py2v_err_8 := ?IError(none)
	py2v_try_8: for {
		counts[py2v_map_key_checked1(counts, 'zz') or {
			py2v_err_8 = err
			break py2v_try_8
		}] += 1
		break
	}
	if py2v_raised_8 := py2v_err_8 {
		if e := pyrt.caught(py2v_raised_8, 'KeyError') {
			println('add ${e}')
		} else {
			pyrt.fail(py2v_raised_8)
		}
	}
	mut py2v_err_7 := ?IError(none)
	py2v_try_7: for {
		counts[py2v_map_key_checked1(counts, 'yy') or {
			py2v_err_7 = err
			break py2v_try_7
		}] = py2v_integer_mul1(counts[py2v_map_key_checked1(counts, 'yy') or {
			py2v_err_7 = err
			break py2v_try_7
		}], 3, 'keyerror_write.py:15', 'multiplication')
		break
	}
	if py2v_raised_7 := py2v_err_7 {
		if e := pyrt.caught(py2v_raised_7, 'KeyError') {
			println('multiply ${e}')
		} else {
			pyrt.fail(py2v_raised_7)
		}
	}
	mut py2v_err_6 := ?IError(none)
	py2v_try_6: for {
		bump_py(mut counts, 'xx') or {
			py2v_err_6 = err
			break py2v_try_6
		}
		break
	}
	if py2v_raised_6 := py2v_err_6 {
		if e := pyrt.caught(py2v_raised_6, 'KeyError') {
			println('in function ${e}')
		} else {
			pyrt.fail(py2v_raised_6)
		}
	}
	mut graph := map[int][]int{
		1: [2]
	}
	mut py2v_err_5 := ?IError(none)
	py2v_try_5: for {
		graph[py2v_map_key_checked1(graph, 7) or {
			py2v_err_5 = err
			break py2v_try_5
		}] << 1
		break
	}
	if py2v_raised_5 := py2v_err_5 {
		if e := pyrt.caught(py2v_raised_5, 'KeyError') {
			println('append ${e}')
		} else {
			pyrt.fail(py2v_raised_5)
		}
	}
	mut py2v_err_4 := ?IError(none)
	py2v_try_4: for {
		graph[py2v_map_key_checked1(graph, 8) or {
			py2v_err_4 = err
			break py2v_try_4
		}][0] = 1
		break
	}
	if py2v_raised_4 := py2v_err_4 {
		if e := pyrt.caught(py2v_raised_4, 'KeyError') {
			println('item store ${e}')
		} else {
			pyrt.fail(py2v_raised_4)
		}
	}
	mut grid := map[string]map[string]int{
		'a': {
			'b': 1
		}
	}
	mut py2v_err_3 := ?IError(none)
	py2v_try_3: for {
		grid[py2v_map_key_checked1(grid, 'a') or {
			py2v_err_3 = err
			break py2v_try_3
		}][py2v_map_key_checked1(grid[py2v_map_key_checked1(grid, 'a') or {
			py2v_err_3 = err
			break py2v_try_3
		}], 'zz') or {
			py2v_err_3 = err
			break py2v_try_3
		}] += 1
		break
	}
	if py2v_raised_3 := py2v_err_3 {
		if e := pyrt.caught(py2v_raised_3, 'KeyError') {
			println('nested add ${e}')
		} else {
			pyrt.fail(py2v_raised_3)
		}
	}
	mut py2v_err_2 := ?IError(none)
	py2v_try_2: for {
		grid[py2v_map_key_checked1(grid, 'q') or {
			py2v_err_2 = err
			break py2v_try_2
		}]['b'] = 1
		break
	}
	if py2v_raised_2 := py2v_err_2 {
		if e := pyrt.caught(py2v_raised_2, 'KeyError') {
			println('nested store ${e}')
		} else {
			pyrt.fail(py2v_raised_2)
		}
	}
	mut py2v_err_1 := ?IError(none)
	py2v_try_1: for {
		counts.delete(py2v_map_key_checked1(counts, 'nope') or {
			py2v_err_1 = err
			break py2v_try_1
		})
		break
	}
	if py2v_raised_1 := py2v_err_1 {
		if e := pyrt.caught(py2v_raised_1, 'KeyError') {
			println('del ${e}')
		} else {
			pyrt.fail(py2v_raised_1)
		}
	}
	println((counts.len).str() + ' ' + (graph.len).str() + ' ' + (grid.len).str() + ' ' + (grid[py2v_map_key1(grid, 'a')].len).str())
	counts[py2v_map_key1(counts, 'a')] += 4
	counts[py2v_map_key1(counts, 'a')] = py2v_integer_mul1(counts[py2v_map_key1(counts, 'a')], 3, 'keyerror_write.py:46', 'multiplication')
	bump_py(mut counts, 'a')!
	graph[py2v_map_key1(graph, 1)] << 3
	graph[py2v_map_key1(graph, 1)][0] += 10
	grow(mut graph[py2v_map_key1(graph, 1)])
	grid[py2v_map_key1(grid, 'a')][py2v_map_key1(grid[py2v_map_key1(grid, 'a')], 'b')] += 5
	grid[py2v_map_key1(grid, 'a')]['c'] = 2
	grid[py2v_map_key1(grid, 'a')].delete(py2v_map_key1(grid[py2v_map_key1(grid, 'a')], 'c'))
	println('${counts} ${graph[py2v_map_key1(graph, 1)]} ${grid}')
}

fn main() {
	py2v_entry1() or { pyrt.fail(err) }
}
