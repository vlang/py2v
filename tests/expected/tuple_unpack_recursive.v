module main

import math

fn max_difference(a []int) (int, int) {
	if a.len == 1 {
		return a[0], a[0]
	}
	first := a[..math.divide_floored[int](a.len, 2).quot]
	second := a[math.divide_floored[int](a.len, 2).quot..]
	small1, big1 := max_difference(first)
	small2, big2 := max_difference(second)
	return math.min(small1, small2), math.max(big1, big2)
}

fn fibonacci_pair(n int) (int, int) {
	mut walk := fn (step int) (int, int) { panic('uninitialized recursive closure') }
	walk = fn [mut walk] (step int) (int, int) {
		if step == 0 {
			return 0, 1
		}
		a, b := walk(step - 1)
		return b, a + b
	}
	low, high := walk(n)
	return low, high
}

fn main_func() {
	small, big := max_difference([3, 9, 1, 7])
	println('${small} ${big} ${big - small}')
	x, y := fibonacci_pair(10)
	println('${x} ${y}')
}

fn main() {
	main_func()
}
