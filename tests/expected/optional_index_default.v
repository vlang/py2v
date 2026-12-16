module main

fn find_last(values []int, target int, right ?int) int {
	py2v_right1 := right or { values.len - 1 }
	if py2v_right1 < 0 {
		return -1
	}
	if values[py2v_right1] == target {
		return py2v_right1
	}
	return find_last(values, target, py2v_right1 - 1)
}

fn fallback() int {
	println('fallback')
	return 7
}

fn choose(index ?int) int {
	println('before')
	py2v_index2 := index or { fallback() }
	return py2v_index2
}

fn main() {
	println(find_last([4, 5, 4], 4, none))
	println(find_last([4, 5, 4], 4, 0))
	println(find_last([4, 5, 4], 8, none))
	println(choose(0))
	println(choose(none))
}
