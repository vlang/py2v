module main

import pyrt
import strings

fn examine_py(value string) ! {
	println(pyrt.to_str(pyrt.invoke(pyrt.box(value), 'capitalize')))
	println(pyrt.to_str(pyrt.invoke(pyrt.box(value), 'upper')))
	println((if pyrt.to_bool(pyrt.invoke(pyrt.box(value), 'isalpha')) { 'True' } else { 'False' }).str() + ' ' + (if pyrt.to_bool(pyrt.invoke(pyrt.box(value), 'isalnum')) {
		'True'
	} else {
		'False'
	}).str() + ' ' + (if pyrt.to_bool(pyrt.invoke(pyrt.box(value), 'isdigit')) {
		'True'
	} else {
		'False'
	}).str())
	println((if pyrt.to_bool(pyrt.invoke(pyrt.box(value), 'islower')) { 'True' } else { 'False' }).str() + ' ' + (if pyrt.to_bool(pyrt.invoke(pyrt.box(value), 'isupper')) {
		'True'
	} else {
		'False'
	}).str() + ' ' + (if py2v_string_is_space1(value) { 'True' } else { 'False' }).str())
	println(py2v_bytes_text1(value.runes().filter(it <= 127).map(u8(it))))
	println(py2v_bytes_text1(value.runes().map(if it <= 255 { u8(it) } else { u8(63) })))
	println(pyrt.to_str(pyrt.join(pyrt.box(pyrt.box('-')), pyrt.box(value))!))
}

fn py2v_string_is_space1(text string) bool {
	return text != '' && text.trim(' \t\n\r\u000b\u000c\u001c\u001d\u001e\u001f\u0085\u00a0\u1680\u2000\u2001\u2002\u2003\u2004\u2005\u2006\u2007\u2008\u2009\u200a\u2028\u2029\u202f\u205f\u3000') == ''
}

fn py2v_bytes_text1(value []u8) string {
	quote := if u8(39) in value && u8(34) !in value { u8(34) } else { u8(39) }
	mut text := strings.new_builder(value.len + 3)
	text.write_u8(98)
	text.write_u8(quote)
	for byte_value in value {
		if byte_value == quote || byte_value == 92 {
			text.write_u8(92)
			text.write_u8(byte_value)
			continue
		}
		match byte_value {
			9 { text.write_string('\\t') }
			10 { text.write_string('\\n') }
			13 { text.write_string('\\r') }
			32...126 { text.write_u8(byte_value) }
			else { text.write_string('\\x' + '${byte_value:02x}') }
		}
	}
	text.write_u8(quote)
	return text.str()
}

fn py2v_entry1() ! {
	examine_py('ßİ')!
	examine_py('²٣')!
	examine_py('\x1c ')!
	examine_py('é🙂')!
}

fn main() {
	py2v_entry1() or { pyrt.fail(err) }
}
