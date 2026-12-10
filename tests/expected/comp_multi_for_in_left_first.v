module main

pub struct Holder {
pub mut:
	v int
}

fn (mut self Holder) init() {
	self.v = 1
}

pub fn py2v_new_holder() Holder {
	mut py2v_instance := Holder{}
	py2v_instance.init()
	return py2v_instance
}

fn emit(mut h Holder, x int) int {
	println('emit')
	h.v = 2
	return x
}

fn f(xs []int, ys []int) {
	mut h := py2v_new_holder()
	py2v_left2 := h.v
	mut py2v_comp1 := []int{}
	for x in xs {
		for y in ys {
			py2v_comp1 << emit(mut h, x)
		}
	}
	println(if (py2v_left2 in py2v_distinct1(py2v_comp1)) { 'True' } else { 'False' })
	py2v_left4 := h.v
	mut py2v_comp3 := []int{}
	for x in xs {
		for y in ys {
			py2v_comp3 << emit(mut h, x)
		}
	}
	println(if (py2v_left4 !in py2v_distinct1(py2v_comp3)) { 'True' } else { 'False' })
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
	f([1], [0])
}
