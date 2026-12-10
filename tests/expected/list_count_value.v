module main

fn or_gate(input_1 int, input_2 int) int {
	return int([input_1, input_2].count(it == 1) != 0)
}

fn zeros(a f64, b f64, c f64) int {
	return [a, b, c].count(it == 0)
}

fn main_func() {
	println(or_gate(0, 0))
	println(or_gate(1, 0))
	println(zeros(0, 2.5, 0))
	xs := [1, 2, 2, 3, 2]
	println(xs.count(it == 2))
	println([4, 4, 5].count(it == 4))
	names := ['a', 'b', 'a']
	println(names.count(it == 'a'))
	word := 'banana'
	println(py2v_string_search1(word, 'a', 0, 9223372036854775807, 'count'))
	println(py2v_string_search1('abcabc', 'bc', 0, 9223372036854775807, 'count'))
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

fn main() {
	main_func()
}
