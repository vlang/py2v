module main

fn shell_guard(value string) bool {
	return py2v_string_affix1(value, '\${', 0, 9223372036854775807, false)
}

fn joined(value string) string {
	return 'a\${b}c' + value
}

fn braced(value string) string {
	return '\${not an expression}'
}

fn plain_dollar(value string) string {
	return 'costs $5 and $ alone'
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
	println(if shell_guard('\${x}') { 'True' } else { 'False' })
	println(joined('z'))
	println(braced('z'))
	println(plain_dollar('z'))
}
