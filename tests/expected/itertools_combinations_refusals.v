module main

import arrays

fn shown(values []int) {
	py2v_unsupported_list_identity1() // py2v: shown: 9: shared list passed to an unresolved call; cannot preserve native list identity at this boundary
}

fn stored(values []int) [][2]int {
	py2v_unsupported_list_identity1() // py2v: stored: 15: shared list passed to an unresolved call; cannot preserve native list identity at this boundary
}

fn compared(values []int) int {
	py2v_unsupported_list_identity1() // py2v: compared: 22: shared list passed to an unresolved call; cannot preserve native list identity at this boundary
}

fn sliced(values []int) int {
	py2v_unsupported_list_identity1() // py2v: sliced: 30: shared list passed to an unresolved call; cannot preserve native list identity at this boundary
}

fn described(combo []int) int {
	return combo.len
}

fn passed(values []int) int {
	py2v_unsupported_list_identity1() // py2v: passed: 40: shared list passed to an unresolved call; cannot preserve native list identity at this boundary
}

fn keyword(values []int) int {
	py2v_unsupported_list_identity1() // py2v: keyword: 45: shared list passed to an unresolved call; cannot preserve native list identity at this boundary
}

fn starred(values []int) int {
	py2v_unsupported_list_identity1() // py2v: starred: 52: shared list passed to an unresolved call; cannot preserve native list identity at this boundary
}

fn unstated(values []int, r int) int {
	py2v_unsupported_list_identity1() // py2v: unstated: 59: shared list passed to an unresolved call; cannot preserve native list identity at this boundary
}

fn after_loop(values []int) int {
	py2v_unsupported_list_identity1() // py2v: after_loop: 65: shared list passed to an unresolved call; cannot preserve native list identity at this boundary
}

fn listed(values []int) int {
	py2v_unsupported_list_identity1() // py2v: listed: 72: shared list passed to an unresolved call; cannot preserve native list identity at this boundary
}

// py2v: module-level list refusal: <module@75>: 9: shared list passed to an unresolved call; cannot preserve native list identity at this boundary

// py2v: module-level list refusal: <module@76>: 15: shared list passed to an unresolved call; cannot preserve native list identity at this boundary

// py2v: module-level list refusal: <module@77>: 45: shared list passed to an unresolved call; cannot preserve native list identity at this boundary

// py2v: module-level list refusal: <module@78>: 72: shared list passed to an unresolved call; cannot preserve native list identity at this boundary

const py2v_list_identity_module_guard1 = py2v_unsupported_list_identity_module1()

@[noreturn]
fn py2v_unsupported_list_identity1() {
	panic('py2v_unsupported_list_identity: list aliases cannot be preserved')
}

fn main() {
	shown([1, 2, 3])
	println('${stored([1, 2, 3])} ${compared([1, 2, 3])} ${sliced([1, 2, 3, 4])} ${passed([
		1,
		2,
		3,
	])}')
	println('${keyword([1, 2, 3])} ${starred([1, 2, 3])} ${unstated([1, 2, 3], 2)} ${after_loop([
		1,
		2,
		3,
	])}')
	println(listed([1, 2, 3]))
}
