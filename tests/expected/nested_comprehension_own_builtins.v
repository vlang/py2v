module main

fn any_(_ []int) int {
	return 32
}

fn len(_ []int) int {
	return 11
}

fn sum(values []int) int {
	return values[0] + 100
}

fn list(_ []int) []int {
	return [42]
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
	xs := [1, 2]
	println(xs.map(fn (py2v_comp_item1 int) int {
		return any_([1, 2][..0].map(py2v_comp_item1 + it))
	}))
	println(xs.map(fn (py2v_comp_item2 int) int {
		return len(py2v_distinct1([1, 2].map(py2v_comp_item2 + it)))
	}))
	println(xs.map(fn (py2v_comp_item3 int) []int {
		return list([1, 2][..0].map(py2v_comp_item3 + it))
	}))
	println(xs.map(fn (py2v_comp_item4 int) int {
		return sum([1, 2].map(py2v_comp_item4 + it))
	}))
}
