module main

import strings

fn show(data ?[]u8) {
	if data != none {
		println((py2v_optional_bytes_text1(data)).str() + ' ' + ('<${py2v_optional_bytes_text1(data)}>').str() + ' ' + (py2v_optional_bytes_text1(data)).str())
	} else {
		println('no data')
	}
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

fn py2v_optional_bytes_text1[T](value T) string {
	$if T is $option {
		$compile_error('py2v_unsupported_optional_sequence_text: V shows a set, a tuple or bytes that may be None as a list')
	} $else {
		return py2v_bytes_text1(value)
	}
}

fn main() {
	show([u8(0x69), 0x74, 0x27, 0x73, 0x0a])
	show([]u8{})
	show(none)
}
