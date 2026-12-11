module main

import arrays

fn shown(values []int) {
	py2v_unsupported_list_identity1() // py2v: shown: 9: shared list passed to an unresolved call; cannot preserve native list identity at this boundary
}

fn keyed(values []int) map[[]int]int {
	py2v_unsupported_list_identity1() // py2v: keyed: 15: shared list passed to an unresolved call; cannot preserve native list identity at this boundary
}

fn sliced(values []int) int {
	py2v_unsupported_list_identity1() // py2v: sliced: 22: shared list passed to an unresolved call; cannot preserve native list identity at this boundary
}

fn keyword(values []int) int {
	py2v_unsupported_list_identity1() // py2v: keyword: 29: shared list passed to an unresolved call; cannot preserve native list identity at this boundary
}

fn unstated(values []int) int {
	py2v_unsupported_list_identity1() // py2v: unstated: 36: shared list passed to an unresolved call; cannot preserve native list identity at this boundary
}

fn generator(values []int) bool {
	py2v_unsupported_list_identity1() // py2v: generator: 42: shared list passed to an unresolved call; cannot preserve native list identity at this boundary
}

// py2v: module-level list refusal: <module@45>: 9: shared list passed to an unresolved call; cannot preserve native list identity at this boundary

// py2v: module-level list refusal: <module@46>: 15: shared list passed to an unresolved call; cannot preserve native list identity at this boundary

const py2v_list_identity_module_guard1 = py2v_unsupported_list_identity_module1()

@[noreturn]
fn py2v_unsupported_list_identity1() {
	panic('py2v_unsupported_list_identity: list aliases cannot be preserved')
}

fn main() {
	shown([1, 2])
	println((keyed([1, 2])).str() + ' ' + (sliced([1, 2, 3])).str() + ' ' + (keyword([
		1,
		2,
	])).str() + ' ' + (unstated([1, 2])).str() + ' ' + (if generator([1, 2]) {
		'True'
	} else {
		'False'
	}).str())
}
