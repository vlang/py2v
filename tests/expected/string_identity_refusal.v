module main

fn py2v_unsupported_str_identity() string {
	return 'a user function'
}

fn rebuilt(value string) bool {
	return py2v_unsupported_str_identity1('V strings do not retain Python object identity')
}

fn main() {
	s := '0123'
	println(if rebuilt(s) { 'True' } else { 'False' })
	println(py2v_unsupported_str_identity1('V strings do not retain Python object identity'))
}
