module main

import pyrt

type Any = pyrt.Value

fn identity(value Any) Any {
	return value
}

fn lines(value string) {
	slots := [py2v_string_splitlines1(value, true)]
	println(pyrt.str(pyrt.box(slots[0])))
	println(pyrt.str(pyrt.box(identity(pyrt.box(py2v_string_splitlines1(value, false))))))
	println('lines=${pyrt.str(pyrt.box(py2v_string_splitlines1(value, true)))}')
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

fn main() {
	lines('a\r\nb c\n')
	lines('é ')
}
