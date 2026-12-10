module main

fn comp_text(xs []int, ys []int) string {
	mut py2v_comp1 := []int{}
	for x in xs {
		for y in ys {
			py2v_comp1 << x + y
		}
	}
	return '${py2v_distinct1(py2v_comp1).sorted()}'
}

fn labelled(xs []int) string {
	return 'x:' + '${py2v_distinct1(xs).sorted()}'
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
	println(comp_text([1, 2, 3], [10, 20]))
	println(labelled([3, 1, 2, 1]))
}
