module main

import strings

fn fill(text string) {
	println(py2v_zfill1(text, 5))
	println(py2v_zfill1(text, 3))
}

fn pad(text string) {
	println(py2v_string_center1(text, 6, ' ', -1))
	println(py2v_string_center1(text, 6, ' ', 1))
	println(py2v_string_center1(text, 6, '*', -1))
	println(py2v_string_center1(text, 6, '-', 1))
	println(py2v_string_center1(text, 6, ' ', 0))
	println(py2v_string_center1(text, 7, '-', 0))
}

fn py2v_zfill1(text string, width int) string {
	length := text.len_utf8()
	if width <= length { return text }
	zeros := strings.repeat(`0`, width - length)
	if text.len > 0 && (text[0] == `+` || text[0] == `-`) {
		return text[..1] + zeros + text[1..]
	}
	return zeros + text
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
	fill('42')
	fill('hello')
	pad('hi')
	pad('abc')
}
