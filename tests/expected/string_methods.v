module main

import pyrt

fn main_func() {
	s := '  hello world  '
	stripped := s.trim(' \t\n\r\u000b\u000c\u001c\u001d\u001e\u001f\u0085\u00a0\u1680\u2000\u2001\u2002\u2003\u2004\u2005\u2006\u2007\u2008\u2009\u200a\u2028\u2029\u202f\u205f\u3000')
	println(stripped)
	words := 'one,two,three'.split(',')
	println(pyrt.str(pyrt.box(words)))
	joined := ['a', 'b', 'c'].join('-')
	println(joined)
	println('HELLO')
	println('world')
	replaced := py2v_string_replace1('hello', 'l', 'x', -1)
	println(replaced)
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

fn main() {
	main_func()
}
