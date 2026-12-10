module main

import arrays

fn main() {
	mut a := [i64(9223372036854775807)]
	println(arrays.append[i64](a, [2]))
	b := [-i64(9223372036854775807), 1]
	println(arrays.append[i64](b, [2]))
	c := [i64(9223372036854775807)]
	println(arrays.append[i64](c, [2]))
	a = [2, 3]
	println(arrays.append[i64](a, [2]))
}
