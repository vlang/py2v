module main

import os

fn min_gap(values []int) int {
	mut gap := -1
	py2v_range_stop1 := int(values.len)
	for i in int(1) .. py2v_range_stop1 {
		d := values[i] - values[i - 1]
		if gap == -1 || d < gap {
			gap = d
		}
	}
	return if gap < i64(9223372036854775807) { gap } else { 0 }
}

fn main() {
	println(min_gap([1, 4, 6, 10]))
	println([
		(if min_gap([7]) != i64(9223372036854775807) { 'True' } else { 'False' }).str(),
		(if int(9223372036854775806) > 0 { 'True' } else { 'False' }).str(),
		(if int(-9223372036854775808) < 0 { 'True' } else { 'False' }).str(),
	].join(' '))
}
