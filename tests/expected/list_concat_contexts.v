module main

import arrays

fn total(values []int) int {
	return py2v_integer_sum1(values, 0, 'list_concat_contexts.py:2')
}

fn tail(values []int) []int {
	return values[1..]
}

fn joined(head []int, rest []int) []int {
	return arrays.append[int](head[..1], rest)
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

@[inline]
fn py2v_integer_mul1(a int, b int, site string, operation string) int {
	max := int(9223372036854775807)
	min := -max - 1
	if (a > 0 && ((b > 0 && a > max / b) || b < min / a)) || (a < 0 && ((b > 0 && a < min / b) || (b < 0 && a < max / b))) {
		py2v_integer_overflow1(site, operation)
	}
	return a * b
}

fn py2v_slice_step1[T](values []T, lower ?int, upper ?int, step int) []T {
	if step == 0 {
		panic('ValueError: slice step cannot be zero')
	}
	n := values.len
	min_index := if step < 0 { -1 } else { 0 }
	max_index := if step < 0 { n - 1 } else { n }
	mut start := if step < 0 { max_index } else { min_index }
	mut stop := if step < 0 { min_index } else { max_index }
	if bound := lower {
		offset := if bound < 0 { bound + n } else { bound }
		start = if offset < min_index {
			min_index
		} else if offset > max_index {
			max_index
		} else {
			offset
		}
	}
	if bound := upper {
		offset := if bound < 0 { bound + n } else { bound }
		stop = if offset < min_index {
			min_index
		} else if offset > max_index {
			max_index
		} else {
			offset
		}
	}
	mut result := []T{}
	for index := start; if step < 0 { index > stop } else { index < stop }; index += step {
		result << values[index]
		if (step < 0 && step <= stop - index) || (step > 0 && step >= stop - index) {
			break
		}
	}
	return result
}

fn main() {
	values := [3, 1, 2]
	println(total(arrays.append[int](tail(values), values[..1])))
	println(arrays.append[int](values[1..], values[..1]).map(py2v_integer_mul1(it, 10, 'list_concat_contexts.py:15', 'multiplication')))
	for n in arrays.append[int](tail(values), [0]) {
		println(n)
	}
	println(joined(values, [9, 8]))
	println([arrays.append[int](tail(values), [0]).sorted().str(),
		(arrays.max(arrays.append[int](values[1..], [7])) or { panic('!') }).str(),
		(arrays.min(arrays.append[int]([5], tail(values))) or { panic('!') }).str()].join(' '))
	println('${arrays.append[int](tail(values), values)[2]} ${arrays.append[int](values[1..], values).len}')
	println([
		(if arrays.append[int](tail(values), [0]) == [1, 2, 0] { 'True' } else { 'False' }).str(),
		(if arrays.append[int](values[..1], values[1..]) != values { 'True' } else { 'False' }).str(),
	].join(' '))
	println([
		(if (2 in arrays.append[int](tail(values), [5])) { 'True' } else { 'False' }).str(),
		(if (5 !in arrays.append[int](values[1..], values[..1])) { 'True' } else { 'False' }).str(),
	].join(' '))
	names := ['a', 'b']
	println(arrays.append[string](names.map(it.to_upper()), names[1..]).join('-'))
	table := {
		'k': arrays.append[int](tail(values), [6])
	}
	println(table)
	println(arrays.append[int](values[..2], [4]).str().str() + ' ' + ('${arrays.append[int](tail(values), [5])}').str())
	first := [1, 2]
	second := [3]
	println((if first == second { 'True' } else { 'False' }).str() + ' ' + arrays.append[int](first, second)[1..].str() + ' ' + (py2v_slice_step1[int](arrays.append[int](first, second), ?int(none), ?int(none), -1)).str())
	println((if (2 in first) { 'True' } else { 'False' }).str() + ' ' + arrays.append[string](names, names)[1..].str() + ' ' + (py2v_slice_step1[int](arrays.append[int](tail(values), [0]), ?int(none), ?int(none), -2)).str())
}
