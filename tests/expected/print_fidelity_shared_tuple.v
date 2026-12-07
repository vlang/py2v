module main

import pyrt

fn matrix_chain_order(array []int) []&pyrt.ListRef[&pyrt.ListRef[int]] {
	n := array.len
	mut matrix := pyrt.list_ref[&pyrt.ListRef[int]](py2v_range_array1(0, py2v_range_bound1(n), 1).map(pyrt.list_ref[int](py2v_range_array1(0, py2v_range_bound1(n), 1).map(0))))
	mut sol := pyrt.list_ref[&pyrt.ListRef[int]](py2v_range_array1(0, py2v_range_bound1(n), 1).map(pyrt.list_ref[int](py2v_range_array1(0, py2v_range_bound1(n), 1).map(0))))
	py2v_range_stop1 := int(n)
	for chain_length in int(2) .. py2v_range_stop1 {
		py2v_range_stop2 := int(n - chain_length + 1)
		for a in int(1) .. py2v_range_stop2 {
			b := int(a + chain_length) - 1
			matrix.items[a].items[b] = 1000000000
			py2v_range_start3 := int(a)
			py2v_range_stop4 := int(b)
			for c in py2v_range_start3 .. py2v_range_stop4 {
				cost := int(matrix.items[a].items[c] + matrix.items[c + 1].items[b]) + int(py2v_integer_mul1(int(py2v_integer_mul1(array[a - 1], array[c], 'print_fidelity_shared_tuple.py:14', 'multiplication')), array[b], 'print_fidelity_shared_tuple.py:14', 'multiplication'))
				if cost < matrix.items[a].items[b] {
					matrix.items[a].items[b] = cost
					sol.items[a].items[b] = c
				}
			}
		}
	}
	return [matrix, sol]
}

fn rows(n int) []&pyrt.ListRef[int] {
	mut first := pyrt.list_ref[int]([0].repeat(n))
	second := pyrt.list_ref[int]([1].repeat(n))
	first.items[0] = 7
	return [first, second]
}

@[inline]
fn py2v_range_bound1[T](value T) int {
	$if T is $int || T is bool {
		return int(value)
	} $else $if T is $sumtype {
		$for variant in T.variants {
			$if variant is $int || variant is bool {
				if value is variant {
					return int(value)
				}
			}
		}
		panic('TypeError: range needs integer bounds')
	} $else {
		$compile_error('py2v_unsupported_range_bound: range needs integer bounds')
	}
}

fn py2v_range_array1(start int, stop int, step int) []int {
	if step == 0 {
		panic('ValueError: range() arg 3 must not be zero')
	}
	mut values := []int{}
	for current := start; if step > 0 { current < stop } else { current > stop }; current += step {
		values << current
		if step > 0 {
			if u64(step) >= u64(stop) - u64(current) { break }
		} else if u64(0) - u64(step) >= u64(current) - u64(stop) {
			break
		}
	}
	return values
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

fn py2v_tuple_text1[T](values []T) string {
	mut items := []pyrt.Value{cap: values.len}
	for value in values {
		items << pyrt.box(value)
	}
	return pyrt.str(pyrt.tuple_of(...items))
}

fn main() {
	println(py2v_tuple_text1(matrix_chain_order([10, 30, 5])))
	result := matrix_chain_order([30, 35, 15, 5])
	println(py2v_tuple_text1(result))
	println('tables: ${py2v_tuple_text1(result)} ${result.len}')
	println(py2v_tuple_text1(matrix_chain_order([1, 2])))
	println('${py2v_tuple_text1(matrix_chain_order([4, 5, 6]))}!')
	println(py2v_tuple_text1(rows(2)))
	pair := rows(3)
	println('${py2v_tuple_text1(pair)} ${py2v_tuple_text1(rows(1))}')
	py2v_unpack5 := result
	mut matrix := py2v_unpack5[0]
	mut sol := py2v_unpack5[1]
	println('${matrix.items[1].items.str()} ${pyrt.str(pyrt.box(sol))}')
}
