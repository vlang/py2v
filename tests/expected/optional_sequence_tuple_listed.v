module main

import pyrt

type Any = pyrt.Value

// NOTE: Tuple[int, string] — define a struct with named fields
fn pair(n int) ?[]Any {
	return if n != 0 { [2, 'z'] } else { none }
}

fn main() {
	println(py2v_unsupported_optional_sequence_text('V shows a set, a tuple or bytes that may be None as a list'))
}
