module main

import arrays

fn main() {
	for _ in permutations('ab') {
		println('one result')
		break
	}
	println(_.len)
}
