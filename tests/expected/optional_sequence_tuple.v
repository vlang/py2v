module main

fn corner(n int) ?[2]f64 {
	return if n != 0 { [f64(n) / 2, 1.0] } else { none }
}

fn main() {
	println(py2v_unsupported_optional_sequence_text('V shows a set, a tuple or bytes that may be None as a list'))
}
