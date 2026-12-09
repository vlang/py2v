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
	u := 'xyz'
	println(if 'abc'.to_lower() == u { 'True' } else { 'False' })
	println(if s.to_upper() != s { 'True' } else { 'False' })
	println(if s == u { 'True' } else { 'False' })
	println(if (py2v_string_index1(s, 0, none) or { panic(err) }) == (py2v_string_index1(u, 0, none) or { panic(err) }) {
		'True'
	} else {
		'False'
	})
}
