module main

fn describe(xs []int, ys []int) string {
	mut py2v_comp1 := []int{}
	for x in xs {
		for y in ys {
			py2v_comp1 << x + y
		}
	}
	return 'items=${py2v_distinct1(py2v_comp1).sorted()}'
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
	println(describe([1, 2, 3], [10, 20]))
}
