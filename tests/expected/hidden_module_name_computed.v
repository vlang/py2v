module main

fn grow(n int) int {
	return n + py2v_unsupported_hidden_module_name('N')
}

fn main() {
	n := '0123456789'.len_utf8()
	println(grow(1))
}
