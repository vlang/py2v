module main

import arrays

fn extend(path []int, nums []int, index int) []int {
	return arrays.flatten([path, [nums[index]]].clone())
}

fn shifted(board []int, row int, col int) []int {
	return arrays.flatten([board, [row - col, row + col]].clone())
}

fn scaled(values []f64, factor f64) []f64 {
	return arrays.flatten([values, [values[0] * factor]].clone())
}

fn grow(rows [][]int, n int) [][]int {
	return arrays.flatten([rows, [[n, n + 1]]].clone())
}

fn main() {
	base := [1, 2]
	mut longer := extend(base, [7, 8, 9], 2)
	longer << 5
	println('${base} ${longer}')
	println(shifted([4], 3, 1))
	println(scaled([1.5, 2.0], 2.0))
	println(grow([[0, 1]], 2))
}
