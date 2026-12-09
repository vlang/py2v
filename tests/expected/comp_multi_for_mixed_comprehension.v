module main

import math

fn spread(xs []f64, ks []int) int {
	return py2v_distinct1(ks.map(x)).len
}

fn declared(xs []f64, ks []int) int {
	return py2v_distinct1(ks.map(x)).len
}

fn main_func() {
	limits := [f64(1), math.pi]
	println(py2v_distinct1([]int{len: 2, init: index}.map(v_)).len)
	println(spread([1, 2.5], [1, 2]))
}

fn py2v_distinct1[T](a []T) []T {
	mut b := []T{cap: a.len}
	for v in a {
		if v !in b {
			b << v
		}
	}
	return b
}

fn main() {
	main_func()
}
