module main

fn show() {
	println({
		'vals': py2v_distinct1([3, 1, 2, 1]).sorted()
	})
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
	show()
}
