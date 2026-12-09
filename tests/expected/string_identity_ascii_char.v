module main

fn py2v_string_index1(value string, index i64, index_error ?IError) !string {
	chars := value.runes()
	offset := if index < 0 { i64(chars.len) + index } else { index }
	if offset < 0 || offset >= i64(chars.len) {
		return index_error or { error('IndexError: string index out of range') }
	}
	return chars[int(offset)].str()
}

fn main() {
	s := 'abc'
	t := 'bab'
	println(if (py2v_string_index1(s, 0, none) or { panic(err) }) == (py2v_string_index1(t, 1, none) or { panic(err) }) {
		'True'
	} else {
		'False'
	})
	println(if (py2v_string_index1(s, -2, none) or { panic(err) }) == (py2v_string_index1(t, 0, none) or { panic(err) }) {
		'True'
	} else {
		'False'
	})
	println(if (py2v_string_index1(s, 1, none) or { panic(err) }) != (py2v_string_index1(t, -1, none) or { panic(err) }) {
		'True'
	} else {
		'False'
	})
}
