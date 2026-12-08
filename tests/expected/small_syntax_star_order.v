module main

import arrays

fn left() []int {
	println('L')
	return [1]
}

fn right() int {
	println('R')
	return 2
}

fn middle(tag string) []int {
	println(tag)
	return [3]
}

fn main() {
	println(arrays.flatten([left(), [right()]].clone()))
	println(arrays.flatten([[right()], left(), middle('M')].clone()))
}
