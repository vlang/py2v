module main

fn pair_of(n int) ?[]int {
	return if n != 0 { py2v_distinct1([n, n + 1]) } else { none }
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
	println(py2v_unsupported_optional_sequence_text('V shows a set, a tuple or bytes that may be None as a list'))
}
