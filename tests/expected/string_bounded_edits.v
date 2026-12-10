module main

fn edit(text string, count int) {
	println(py2v_string_replace1(text, '', '🙂', count))
	println(py2v_string_replace1(text, 'a', 'x', count))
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
