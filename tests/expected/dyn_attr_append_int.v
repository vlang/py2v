module main

import pyrt

type Any = pyrt.Value

fn evens(items []Any) []int {
	mut out := []int{}
	py2v_range_start1 := int(1)
	py2v_range_stop2 := int(items.len)
	py2v_range_step3 := int(2)
	if py2v_range_step3 == 0 { panic('ValueError: range() arg 3 must not be zero') }
	for position := py2v_range_start1; if py2v_range_step3 > 0 {
		position < py2v_range_stop2
	} else {
		position > py2v_range_stop2
	}; position = py2v_range_next1(position, py2v_range_stop2, py2v_range_step3) {
		if pyrt.eq(pyrt.modulo(items[position], pyrt.box(2)), pyrt.box(0)) {
			out << pyrt.to_exact_int(items[position])
		}
	}
	return out
}

fn words(items []Any) []string {
	mut out := []string{}
	py2v_range_start4 := int(0)
	py2v_range_stop5 := int(items.len)
	py2v_range_step6 := int(2)
	if py2v_range_step6 == 0 { panic('ValueError: range() arg 3 must not be zero') }
	for position := py2v_range_start4; if py2v_range_step6 > 0 {
		position < py2v_range_stop5
	} else {
		position > py2v_range_stop5
	}; position = py2v_range_next1(position, py2v_range_stop5, py2v_range_step6) {
		word := items[position]
		out << pyrt.to_str(word)
	}
	return out
}

fn py2v_range_next1(current int, stop int, step int) int {
	if step > 0 {
		if u64(step) >= u64(stop) - u64(current) {
			return stop
		}
	} else if u64(0) - u64(step) >= u64(current) - u64(stop) {
		return stop
	}
	return current + step
}

@[noreturn]
fn py2v_integer_overflow1(site string, operation string) {
	flush_stdout()
	eprintln('py2v_integer_overflow: ${site}: ${operation} exceeds the V int range')
	exit(1)
}

@[inline]
fn py2v_integer_add1(a int, b int, site string, operation string) int {
	max := int(9223372036854775807)
	min := -max - 1
	if (b > 0 && a > max - b) || (b < 0 && a < min - b) { py2v_integer_overflow1(site, operation) }
	return a + b
}

fn py2v_integer_sum1[T](items []T, start int, site string) int {
	$if (T is $int && T !is u64) || T is bool {
		mut total := start
		for item in items { total = py2v_integer_add1(total, int(item), site, 'sum') }
		return total
	} $else {
		$compile_error('py2v_unsupported_integer_sum: expected native integer elements')
	}
}

fn main() {
	table := [pyrt.box('a'), pyrt.box(1), pyrt.box('b'), pyrt.box(2), pyrt.box('c'), pyrt.box(4)]
	println(evens(table))
	println(words(table))
	println(py2v_integer_sum1(evens(table), 0, 'dyn_attr_append_int.py:20') + 1)
	println(words(table).join('-'))
}
