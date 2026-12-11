module main

import arrays

fn nums() []int {
	return [4, 5]
}

fn main() {
	xs := [1, 2]
	println(arrays.append[int](xs, [3]).str())
	println('${arrays.flatten[int]([nums(), [nums().len]]).str()} ${arrays.append[int]([0], xs).str()}')
	ys := ['a']
	println((1).str() + ' ' + arrays.append[string](ys, ['b']).str())
	println('n|${arrays.append[int](xs, [xs.len])}')
}
