module main

import arrays
import pyrt

fn reversed_copy(items []string) []string {
	return py2v_slice_step1(items, ?int(none), ?int(none), -1)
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
	mut words := ['a']
	more := ['b', 'c']
	py2v_items1 := py2v_slice_step1(more, ?int(none), ?int(none), -1)
	words << py2v_items1
	println(words)
	py2v_items2 := arrays.append(more, words)
	words << py2v_items2
	println(words)
	py2v_items3 := reversed_copy(more)
	words << py2v_items3
	println(words)
	mut numbers := [1]
	py2v_items4 := py2v_slice_step1([2, 3], ?int(none), ?int(none), -1)
	numbers << py2v_items4
	py2v_items5 := arrays.append(numbers, [4])
	numbers << py2v_items5
	println(numbers)
	mut ratios := [0.5]
	py2v_items6 := arrays.append(ratios, [1.5])
	ratios << py2v_items6
	py2v_items7 := py2v_slice_step1(ratios, ?int(none), ?int(none), -1)
	ratios << py2v_items7
	println(ratios)
	mut kept := pyrt.list_ref[string](['s'])
	alias := kept
	mut py2v_old8 := kept
	py2v_items9 := py2v_slice_step1(more, ?int(none), ?int(none), -1)
	py2v_old8.items << py2v_items9
	kept = py2v_old8
	py2v_items10 := py2v_slice_step1(more, ?int(none), ?int(none), -1)
	kept.items << py2v_items10
	println('${pyrt.str(pyrt.box(kept))} ${pyrt.str(pyrt.box(alias))}')
}
