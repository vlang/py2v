module main

import arrays

fn shown(values []int) {
	py2v_unsupported_list_identity1() // py2v: shown: 9: shared list passed to an unresolved call; cannot preserve native list identity at this boundary
}

fn stored(values []int) [][2]int {
	py2v_unsupported_list_identity1() // py2v: stored: 15: shared list passed to an unresolved call; cannot preserve native list identity at this boundary
}

fn keyword(values []int) int {
	py2v_unsupported_list_identity1() // py2v: keyword: 22: shared list passed to an unresolved call; cannot preserve native list identity at this boundary
}

fn unstated(values []int, r int) int {
	py2v_unsupported_list_identity1() // py2v: unstated: 29: shared list passed to an unresolved call; cannot preserve native list identity at this boundary
}

fn generator(values []int) bool {
	py2v_unsupported_list_identity1() // py2v: generator: 35: shared list passed to an unresolved call; cannot preserve native list identity at this boundary
}

// py2v: module-level list refusal: <module@38>: 9: shared list passed to an unresolved call; cannot preserve native list identity at this boundary

// py2v: module-level list refusal: <module@39>: 15: shared list passed to an unresolved call; cannot preserve native list identity at this boundary

const py2v_list_identity_module_guard1 = py2v_unsupported_list_identity_module1()

@[noreturn]
fn py2v_unsupported_list_identity1() {
	panic('py2v_unsupported_list_identity: list aliases cannot be preserved')
}

fn main() {
	shown([1, 2])
	println((stored([1, 2])).str() + ' ' + (keyword([1, 2])).str() + ' ' + (unstated([
		1,
		2,
	], 2)).str() + ' ' + (if generator([1, 2]) { 'True' } else { 'False' }).str())
}
