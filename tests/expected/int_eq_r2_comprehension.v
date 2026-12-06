module main

import pyrt

type Any = pyrt.Value

fn check(x Any, rows [][]int) {
	ys := rows.map(it == [1, 2])
	println((if ys[0] { 'True' } else { 'False' }).str() + ' ' + (if ys[1] {
		'True'
	} else {
		'False'
	}).str())
}

fn main() {
	check(0, [[1, 2], [3, 4]])
}
