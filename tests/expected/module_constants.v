module main

import pyrt

const seconds_per_minute_ = 60

const max_size = 3

const lower_ = 2

const names = ['a', 'b', 'c']

const units = {
	'k': 1000
	'm': 1000000
}

const double = py2v_integer_mul1(max_size, 2, 'module_constants.py:6', 'multiplication')

fn total() int {
	return int(int(py2v_integer_mul1(seconds_per_minute_, max_size, 'module_constants.py:12', 'multiplication')) + lower_) + double
}

fn pick(i int) string {
	return names[i]
}

fn scale(unit string) int {
	return py2v_map_get1[string, int](units, unit)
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

fn py2v_map_get1[K, V](m map[K]V, key K) V {
	if value := m[key] { return value }
	pyrt.fail(pyrt.key_error(pyrt.box(key)))
}

fn main() {
	mut counter := 0
	counter = counter + 1
	println(total())
	println(pick(1))
	println(scale('m'))
	println(counter)
}
