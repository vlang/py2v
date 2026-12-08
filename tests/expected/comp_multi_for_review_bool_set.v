module main

fn flags(xs []int, ys []int) []bool {
	mut py2v_comp1 := []bool{}
	for x in xs {
		for y in ys {
			py2v_comp1 << x > y
		}
	}
	return py2v_unsupported_sorted_bool_set('a sorted set of bools prints in V spelling')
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
	println('[' + flags([1, 3], [2]).map(if it { 'True' } else { 'False' }).join(', ') + ']')
}
