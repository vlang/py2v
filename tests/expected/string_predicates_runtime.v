module main

fn show(flip bool) {
	digits := if flip { 'hello123' } else { '12345' }
	word := if flip { 'HELLO' } else { 'hello' }
	mixed := if flip { 'hello' } else { 'hello123' }
	blank := if flip { 'x' } else { '   ' }
	title := if flip { 'hello world' } else { 'Hello World' }
	println(if (digits.len > 0 && digits.bytes().all(fn (c u8) bool { return c.is_digit() })) {
		'True'
	} else {
		'False'
	})
	println(if (word.len > 0 && word.bytes().all(fn (c u8) bool { return c.is_letter() })) {
		'True'
	} else {
		'False'
	})
	println(if (mixed.len > 0 && mixed.bytes().all(fn (c u8) bool { return c.is_alnum() })) {
		'True'
	} else {
		'False'
	})
	println(if py2v_string_is_space1(blank) { 'True' } else { 'False' })
	println(if word.is_lower() { 'True' } else { 'False' })
	println(if word.is_upper() { 'True' } else { 'False' })
	println(if title.is_title() { 'True' } else { 'False' })
	println(if (digits.len > 0 && digits.bytes().all(fn (c u8) bool { return c.is_letter() })) {
		'True'
	} else {
		'False'
	})
}

fn py2v_string_is_space1(text string) bool {
	return text != '' && text.trim(' \t\n\r\u000b\u000c\u001c\u001d\u001e\u001f\u0085\u00a0\u1680\u2000\u2001\u2002\u2003\u2004\u2005\u2006\u2007\u2008\u2009\u200a\u2028\u2029\u202f\u205f\u3000') == ''
}

fn main() {
	show(false)
	show(true)
}
