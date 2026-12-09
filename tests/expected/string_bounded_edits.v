module main

import pyrt

fn edit(text string, count int) {
	println(py2v_string_replace1(text, '', '🙂', count))
	println(py2v_string_replace1(text, 'a', 'x', count))
	println(pyrt.str(pyrt.box(py2v_string_split_space1(text, count, false))))
	println(pyrt.str(pyrt.box(py2v_string_split_space1(text, count, true))))
	println(pyrt.str(pyrt.box((py2v_string_split1(text, ',', count, false) or { panic('ValueError: ' + err.msg()) }))))
	println(pyrt.str(pyrt.box((py2v_string_split1(text, ',', count, true) or { panic('ValueError: ' + err.msg()) }))))
	println(pyrt.str(pyrt.box(py2v_string_splitlines1(text, true))))
	println(py2v_string_expandtabs1(text, count))
	println(py2v_string_center1(text, 12, '🙂', -1))
	println(py2v_string_center1(text, 12, '🙂', 1))
}

fn py2v_string_replace1(text string, old string, replacement string, limit i64) string {
	if old == '' {
		mut parts := []string{}
		for i, ch in text.runes() {
			if limit < 0 || i64(i) < limit {
				parts << replacement
			}
			parts << ch.str()
		}
		if limit < 0 || i64(text.len_utf8()) < limit {
			parts << replacement
		}
		return parts.join('')
	}
	if limit < 0 {
		return text.replace(old, replacement)
	}
	mut parts := []string{}
	mut offset := 0
	for i64(parts.len / 2) < limit {
		match_at := text.index_after(old, offset) or { break }
		parts << text[offset..match_at]
		parts << replacement
		offset = match_at + old.len
	}
	parts << text[offset..]
	return parts.join('')
}

fn py2v_string_split_space1(text string, limit i64, from_right bool) []string {
	spaces := ' \t\n\r\u000b\u000c\u001c\u001d\u001e\u001f\u0085\u00a0\u1680\u2000\u2001\u2002\u2003\u2004\u2005\u2006\u2007\u2008\u2009\u200a\u2028\u2029\u202f\u205f\u3000'.runes()
	mut chars := text.runes()
	if from_right {
		chars.reverse_in_place()
	}
	mut parts := []string{}
	mut i := 0
	for i < chars.len {
		if chars[i] in spaces {
			i++
			continue
		}
		begin := i
		if limit >= 0 && i64(parts.len) >= limit {
			i = chars.len
		} else {
			for i < chars.len && chars[i] !in spaces {
				i++
			}
		}
		part := chars[begin..i].clone()
		parts << if from_right { part.reverse().string() } else { part.string() }
	}
	return if from_right { parts.reverse() } else { parts }
}

fn py2v_string_split1(text string, sep string, limit i64, from_right bool) ![]string {
	if sep == '' {
		return error('empty separator')
	}
	n := if limit < 0 || limit >= i64(text.len) { 0 } else { int(limit) + 1 }
	return if from_right { text.rsplit_nth(sep, n).reverse() } else { text.split_nth(sep, n) }
}

fn py2v_string_splitlines1(text string, keep bool) []string {
	breaks := '\n\r\u000b\u000c\u001c\u001d\u001e\u0085\u2028\u2029'.runes()
	chars := text.runes()
	mut parts := []string{}
	mut start := 0
	mut i := 0
	for i < chars.len {
		if chars[i] !in breaks {
			i++
			continue
		}
		end := i
		if chars[i] == 13 && i + 1 < chars.len && chars[i + 1] == 10 {
			i++
		}
		i++
		stop := if keep { i } else { end }
		parts << chars[start..stop].string()
		start = i
	}
	if start < chars.len {
		parts << chars[start..].string()
	}
	return parts
}

fn py2v_string_expandtabs1(text string, width int) string {
	mut parts := []string{}
	mut column := 0
	for ch in text.runes() {
		if ch == 9 {
			if width > 0 {
				padding := width - column % width
				parts << ' '.repeat(padding)
				column = 0
			}
		} else {
			parts << ch.str()
			column = if ch == 10 || ch == 13 { 0 } else { column + 1 }
		}
	}
	return parts.join('')
}

fn py2v_string_center1(value string, width int, fill string, side int) string {
	if fill.runes().len != 1 {
		panic('TypeError: The fill character must be exactly one character long')
	}
	length := value.runes().len
	if width <= length {
		return value
	}
	padding := width - length
	left := match side {
		-1 { 0 }
		1 { padding }
		else { padding / 2 + (padding & width & 1) }
	}
	return fill.repeat(left) + value + fill.repeat(padding - left)
}

fn main() {
	edit(' a,a b\r\nc\t🙂 ', 0)
	edit(' aé,a b\r\nc\t🙂 ', 2)
	edit(' a,a b\r\nc\t🙂 ', -1)
}
