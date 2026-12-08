module main

import arrays

fn nums() []int {
	return [4, 5]
}

fn main() {
	xs := [1, 2]
	println(arrays.append(xs, [3]).str())
	println('${arrays.flatten([nums(), [nums().len]].clone()).str()} ${arrays.append([0], xs).str()}')
	ys := ['a']
	println((1).str() + ' ' + arrays.append(ys, ['b']).str())
	println('n|${arrays.flatten([xs, [xs.len]].clone())}')
}
