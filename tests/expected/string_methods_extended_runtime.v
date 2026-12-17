module main

fn show(first bool) {
	s := if first { 'hello world' } else { 'big apple' }
	println(s.to_lower().capitalize())
	println(py2v_ascii_title1(s))
	fruit := if first { 'banana' } else { 'cherry' }
	digits := if first { '123' } else { '12a' }
	letters := if first { 'abc' } else { 'ab1' }
	mixed := if first { 'abc123' } else { 'abc-123' }
	println(py2v_string_search1(fruit, 'a', 0, 9223372036854775807, 'count'))
	println(if (digits.len > 0 && digits.bytes().all(fn (c u8) bool { return c.is_digit() })) {
		'True'
	} else {
		'False'
	})
	println(if (letters.len > 0 && letters.bytes().all(fn (c u8) bool { return c.is_letter() })) {
		'True'
	} else {
		'False'
	})
	println(if (mixed.len > 0 && mixed.bytes().all(fn (c u8) bool { return c.is_alnum() })) {
		'True'
	} else {
		'False'
	})
}

fn py2v_ascii_title1(value string) string {
	mut bytes := value.bytes()
	mut in_cased := false
	for i, b in bytes {
		if b >= 128 { panic('py2v: title of non-ASCII text is unsupported') }
		if b.is_letter() {
			if !in_cased {
				if b >= `a` && b <= `z` { bytes[i] = b - 32 }
			} else if b >= `A` && b <= `Z` {
				bytes[i] = b + 32
			}
			in_cased = true
		} else {
			in_cased = false
		}
	}
	return bytes.bytestr()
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
	show(true)
	show(false)
}
