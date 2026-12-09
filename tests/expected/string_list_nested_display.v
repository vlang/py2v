module main

import pyrt

fn probe(s string) {
	println(pyrt.str(pyrt.box([py2v_string_splitlines1(s, true)])))
	println('(' + pyrt.str(pyrt.box(py2v_string_splitlines1(s, true))) + ',)')
	println('(' + pyrt.str(pyrt.box(s.split('\r'))) + ', ' + pyrt.str(pyrt.box(py2v_split_whitespace1(s))) + ')')
	println(pyrt.str(pyrt.box([s.split('\n')])))
	println('${'(' + pyrt.str(pyrt.box([s.split('b')])) + ',)'}')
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

fn py2v_split_whitespace1(value string) []string {
	return value.split_any(' \t\n\r\u000b\u000c\u001c\u001d\u001e\u001f\u0085\u00a0\u1680\u2000\u2001\u2002\u2003\u2004\u2005\u2006\u2007\u2008\u2009\u200a\u2028\u2029\u202f\u205f\u3000').filter(it != '')
}

fn main() {
	probe('a\r\nb ')
}
