module main

import strings

fn fill(text string) {
	println(py2v_zfill1(text, 5))
	println(py2v_zfill1(text, 2))
	println(py2v_zfill1(text, -1))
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

fn main() {
	fill('+9')
	fill('é')
	fill('')
	fill('-')
	fill('ok')
}
