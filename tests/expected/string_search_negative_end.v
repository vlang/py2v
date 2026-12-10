module main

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

fn py2v_string_search1(text string, needle string, start i64, end i64, method string) int {
	window, offset, valid := py2v_string_search_range1(text, start, end)
	if !valid {
		return if method == 'count' { 0 } else { -1 }
	}
	if needle == '' {
		return match method {
			'count' { window.len_utf8() + 1 }
			'rfind' { offset + window.len_utf8() }
			else { offset }
		}
	}
	if method == 'count' {
		return window.count(needle)
	}
	at := if method == 'rfind' {
		window.last_index(needle) or { return -1 }
	} else {
		window.index(needle) or { return -1 }
	}
	return offset + window[..at].len_utf8()
}

fn py2v_string_affix1(text string, candidate string, start i64, end i64, suffix bool) bool {
	window, _, valid := py2v_string_search_range1(text, start, end)
	if !valid {
		return false
	}
	return if suffix { window.ends_with(candidate) } else { window.starts_with(candidate) }
}

fn main() {
	s := 'abc'
	println(py2v_string_search1(s, '', 0, -100, 'find'))
	println(py2v_string_search1(s, '', 0, -100, 'rfind'))
	println(py2v_string_search1(s, '', 0, -100, 'count'))
	println((if py2v_string_affix1(s, '', 0, -100, false) { 'True' } else { 'False' }).str() + ' ' + (if py2v_string_affix1(s, '', -100, -100, true) {
		'True'
	} else {
		'False'
	}).str())
	println((py2v_string_search1(s, '', -100, -2, 'find')).str() + ' ' + (py2v_string_search1(s, '', 1, -5, 'rfind')).str() + ' ' + (py2v_string_search1(s, '', 2, -3, 'count')).str())
	println((py2v_string_search1('éàü', '', -1, -9, 'rfind')).str() + ' ' + (py2v_string_search1('éàü', 'é', -9, -2, 'count')).str())
}
