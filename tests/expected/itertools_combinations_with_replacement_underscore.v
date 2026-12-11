module main

import arrays

fn main() {
	for _ in combinations_with_replacement('ab', 2) {
		println('one result')
		break
	}
	println(_.len)
}
