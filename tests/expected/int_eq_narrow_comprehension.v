module main

import pyrt

type Any = pyrt.Value

fn get_rows() [][]int {
	return [[1, 2], [3, 4]]
}

fn check(x Any) {
	ys := (fn () map[int]bool {
		mut result := map[int]bool{}
		for x in get_rows() {
			result[x[0]] = x == [1, 2]
		}
		return result
	}())
	println((if ys[1] { 'True' } else { 'False' }).str() + ' ' + (if ys[3] {
		'True'
	} else {
		'False'
	}).str())
}

fn main() {
	check(0)
}
