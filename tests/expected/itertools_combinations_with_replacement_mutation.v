module main

import arrays

fn size(mut xs []int) int {
	py2v_unsupported_list_identity1() // py2v: size: 13: shared list passed to an unresolved call; cannot preserve native list identity at this boundary
}

fn run() {
	py2v_unsupported_list_identity1() // py2v: run: 13: shared list passed to an unresolved call; cannot preserve native list identity at this boundary
}

@[noreturn]
fn py2v_unsupported_list_identity1() {
	panic('py2v_unsupported_list_identity: list aliases cannot be preserved')
}

fn main() {
	run()
}
