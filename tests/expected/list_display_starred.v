module main

import arrays
import pyrt

fn singles() []int {
	values := arrays.append[int]([]int{len: 6 - 1, init: index + 1}.clone(), [25])
	return values
}

fn framed(row []f64) []f64 {
	return arrays.flatten[f64]([[0.0], py2v_slice_step1(row, ?int(none), ?int(none), -1), [0.0]])
}

fn stamp(tag string) []string {
	println('stamp ${tag}')
	return [tag]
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

fn main() {
	mut first := [1, 2]
	second := [5]
	mut both := arrays.flatten[int]([first, [3], second, first])
	both[0] = 10
	both << 6
	println('${first} ${second} ${both}')
	first << 4
	println('${first} ${both}')
	mut copied := first.clone()
	copied << 0
	println('${first} ${copied}')
	println('${singles()} ${framed([1.5, 2.5])}')
	println(arrays.flatten[string]([stamp('a'), stamp('b'), ['c']]))
	doubled := first.map(py2v_integer_mul1(it, 2, 'list_display_starred.py:28', 'multiplication'))
	println('${arrays.append[int](doubled, arrays.append[int](first, second))} ${py2v_slice_step1[int](arrays.append[int](first[1..], [7]), ?int(none), ?int(none), -1)}')
	rows := [[1], [2, 3]]
	println('${arrays.append[[]int](rows, [[4]])} ${arrays.append[[]int](rows[1..], rows[..1])}')
	owner := pyrt.list_ref[string](['o'])
	mut alias := owner
	alias.items << 'p'
	println(arrays.flatten[string]([owner.items, ['q'], alias.items]).str() + ' ' + (pyrt.str(pyrt.box(owner))).str())
	println(arrays.append[int](first, second).len.str() + ' ' + (arrays.max(arrays.append[int](second, first)) or { panic('!') }).str() + ' ' + (if arrays.append[int](first, [0]) == [
		1,
		2,
		4,
		0,
	] {
		'True'
	} else {
		'False'
	}).str())
	println(arrays.flatten[string]([stamp('d'), stamp('e').map(it.to_upper())]).str() + ' ' + arrays.flatten[string]([
		stamp('f'),
		owner.items,
	]).str())
}
