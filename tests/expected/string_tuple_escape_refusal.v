module main

fn make(value string) []string {
	return py2v_unsupported_string_tuple('this use of tuple(str) needs Python object semantics')
}

fn main() {
	println(make('é🙂'))
}
