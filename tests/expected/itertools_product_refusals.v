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

fn starred(pools [][]int) int {
	py2v_unsupported_list_identity1() // py2v: starred: 30: shared list passed to an unresolved call; cannot preserve native list identity at this boundary
}

fn mixed(values []int, word string) int {
	py2v_unsupported_list_identity1() // py2v: mixed: 37: shared list passed to an unresolved call; cannot preserve native list identity at this boundary
}

fn unstated_repeat(values []int, n int) int {
	py2v_unsupported_list_identity1() // py2v: unstated_repeat: 44: shared list passed to an unresolved call; cannot preserve native list identity at this boundary
}

fn generator(values []int) bool {
	py2v_unsupported_list_identity1() // py2v: generator: 50: shared list passed to an unresolved call; cannot preserve native list identity at this boundary
}

// py2v: module-level list refusal: <module@53>: 9: shared list passed to an unresolved call; cannot preserve native list identity at this boundary

// py2v: module-level list refusal: <module@54>: 15: shared list passed to an unresolved call; cannot preserve native list identity at this boundary

// py2v: module-level list refusal: <module@55>: 44: shared list passed to an unresolved call; cannot preserve native list identity at this boundary

const py2v_list_identity_module_guard1 = py2v_unsupported_list_identity_module1()

@[noreturn]
fn py2v_unsupported_list_identity1() {
	panic('py2v_unsupported_list_identity: list aliases cannot be preserved')
}

fn main() {
	shown([1, 2])
	println((stored([1, 2])).str() + ' ' + (compared([1, 2])).str() + ' ' + (starred([
		[1],
		[2],
	])).str() + ' ' + (mixed([1], 'ab')).str())
	println((unstated_repeat([1, 2], 2)).str() + ' ' + (if generator([1, 2]) {
		'True'
	} else {
		'False'
	}).str())
}
