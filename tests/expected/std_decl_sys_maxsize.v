module main

import os
import math

fn smallest(nums []int) int {
	mut best := i64(9223372036854775807)
	for n in nums {
		if n < best {
			best = n
		}
	}
	return best
}

fn largest(nums []int) int {
	mut best := int(-9223372036854775808)
	for n in nums {
		best = math.max(best, n)
	}
	return best
}

fn main_func() {
	println((smallest([3, 1, 2])).str() + ' ' + (if smallest([]) == i64(9223372036854775807) {
		'True'
	} else {
		'False'
	}).str())
	println('${largest([-5, -2])} ${largest([])}')
	println('9223372036854775807 ${int(4611686018427387903)}')
}

fn main() {
	main_func()
}
