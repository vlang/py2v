module main

fn halves(xs []int, ys []int) {
	mut py2v_comp1 := []f64{}
	for x in xs {
		for y in ys {
			py2v_comp1 << py2v_true_div1(x, y)
		}
	}
	println('${py2v_distinct1(py2v_comp1).sorted()}')
}

fn distinct(xs []f64) {
	println('${py2v_distinct1(xs).sorted()}')
}

fn main_func() {
	println('${py2v_distinct1([2.5, 1.5, 2.5]).sorted()}')
	ratios := [0.5, 0.25, 0.5]
	println('${py2v_distinct1(ratios).sorted()}')
	mut counts := [3, 1, 2, 1]
	counts << 3
	println('${py2v_distinct1(counts).sorted()}')
	distinct([1.5, 0.5, 1.5])
	halves([1, 2, 3], [2, 4])
}

fn py2v_true_div1(a f64, b f64) f64 {
	if b == 0 {
		panic('division by zero')
	}
	return a / b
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
