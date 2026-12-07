module main

import os
import arrays

fn min_gap(values []int) int {
	mut gap := i64(9223372036854775807)
	py2v_range_stop1 := int(values.len)
	for i in int(1) .. py2v_range_stop1 {
		gap = arrays.min([gap, values[i] - values[i - 1]]) or { panic('!') }
	}
	return gap
}

fn main() {
	println(min_gap([1, 4, 6, 10]))
	println((if min_gap([7]) == i64(9223372036854775807) { 'True' } else { 'False' }).str() + ' ' + (int(9223372036854775806)).str())
}
