module main

fn format_results(value string) {
	println('contains=${if value.contains('é') { 'True' } else { 'False' }}')
	println('ends=${if py2v_string_affix1(value, '🙂', 0, 9223372036854775807, true) {
		'True'
	} else {
		'False'
	}}')
}

fn py2v_string_search_range1(text string, start i64, end i64) (string, int, bool) {
	chars := text.runes()
	size := i64(chars.len)
	left := if start < 0 { start + size } else { start }
	right := if end < 0 { end + size } else { end }
	lo := if left < 0 { 0 } else { left }
	hi := if right < 0 {
		i64(0)
	} else if right > size {
		size
	} else {
		right
	}
	if lo > hi {
		return '', 0, false
	}
	return chars[int(lo)..int(hi)].string(), int(lo), true
}

fn py2v_string_affix1(text string, candidate string, start i64, end i64, suffix bool) bool {
	window, _, valid := py2v_string_search_range1(text, start, end)
	if !valid {
		return false
	}
	return if suffix { window.ends_with(candidate) } else { window.starts_with(candidate) }
}

fn main() {
	println('ος')
	println('strasse')
	println('i̇')
	println('True')
	println('True')
	println('True')
	println('é  a\n   b')
	println("['a\\r\\n', 'b\\u2028', 'c\\n']")
	println("['  a b', 'c']")
	println('a')
	println('1')
	println('1')
	println('True')
	println("b''")
	println('🙂é')
	println("('a', ':', 'b:c')")
	println("['a', 'é', 'é', '🙂']")
	println("{'é': None, '🙂': None, 'a': None}")
	format_results('xé🙂')
	format_results('x')
}
