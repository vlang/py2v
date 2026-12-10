module main

import arrays

fn extend(path []int, nums []int, index int) []int {
	return arrays.append[int](path, [nums[index]])
}

fn shifted(board []int, row int, col int) []int {
	return arrays.append[int](board, [row - col, row + col])
}

fn scaled(values []f64, factor f64) []f64 {
	return arrays.append[f64](values, [values[0] * factor])
}

fn grow(rows [][]int, n int) [][]int {
	return arrays.append[[]int](rows, [[n, n + 1]])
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
