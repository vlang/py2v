module main

import arrays
import pyrt

fn set_iteration_py(number int) !int {
	py2v_unsupported_list_identity1() // py2v: set_iteration: 8: shared list passed to an unresolved call; cannot preserve native list identity at this boundary
}

fn mutate(mut items []int) int {
	items << 1
	return items.len
}

fn pass_copy() int {
	py2v_unsupported_list_identity1() // py2v: pass_copy: 21: shared list passed to an unresolved call; cannot preserve native list identity at this boundary
}

fn set_iteration(number int) int {
	return set_iteration_py(number) or { pyrt.fail(err) }
}

@[noreturn]
fn py2v_unsupported_list_identity1() {
	panic('py2v_unsupported_list_identity: list aliases cannot be preserved')
}

fn py2v_entry1() ! {
	println(set_iteration_py(123)!)
	println(pass_copy())
}

fn main() {
	py2v_entry1() or { pyrt.fail(err) }
}
