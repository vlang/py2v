module main

import pyrt
import arrays

fn second(mut xs []int) []int {
	py2v_unsupported_list_identity1() // py2v: second: 18: shared list passed to an unresolved call; cannot preserve native list identity at this boundary
}

fn times(py2v_xs_in1 &pyrt.ListRef[int]) int {
	mut xs := unsafe { py2v_xs_in1 }
	xs.items << 2
	return 1
}

fn f() {
	py2v_unsupported_list_identity1() // py2v: f: 18: shared list passed to an unresolved call; cannot preserve native list identity at this boundary
}

@[noreturn]
fn py2v_unsupported_list_identity1() {
	panic('py2v_unsupported_list_identity: list aliases cannot be preserved')
}

fn main() {
	f()
}
