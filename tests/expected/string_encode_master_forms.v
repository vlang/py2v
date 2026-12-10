module main

import strings

const codec = 'ascii'

const handler = 'strict'

fn name() string {
	return 'ascii'
}

fn show(text string) {
	println((py2v_bytes_text1(py2v_string_encode_strict1(text, 127, 'ascii'))).str() + ' ' + (py2v_bytes_text1(text.bytes())).str() + ' ' + (py2v_bytes_text1(py2v_string_encode_strict1(text, 255, 'latin-1'))).str())
	println('${py2v_bytes_text1(text.bytes())} ${py2v_bytes_text1(text.bytes())} ${py2v_bytes_text1(text.bytes())}')
	println('${py2v_bytes_text1(text.bytes())} ${py2v_bytes_text1(text.bytes())} ${py2v_bytes_text1(text.bytes())} ${py2v_bytes_text1(text.bytes())}')
}

fn py2v_string_encode_strict1(text string, maximum int, codec string) []u8 {
	chars := text.runes()
	for i, ch in chars {
		if int(ch) <= maximum {
			continue
		}
		mut end := i + 1
		for end < chars.len && int(chars[end]) > maximum {
			end++
		}
		code := u32(ch)
		shown := if code < 0x100 {
			'\\x${code:02x}'
		} else if code < 0x10000 {
			'\\u${code:04x}'
		} else {
			'\\U${code:08x}'
		}
		where := if end == i + 1 {
			"character '${shown}' in position ${i}"
		} else {
			'characters in position ${i}-${end - 1}'
		}
		eprintln("UnicodeEncodeError: '${codec}' codec can't encode ${where}: ordinal not in range(${maximum + 1})")
		exit(1)
	}
	return chars.map(u8(it))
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

fn main() {
	show('AZ09')
	show('x y~')
	println((py2v_bytes_text1(py2v_string_encode_strict1('AZ09', 127, 'ascii'))).str() + ' ' + (py2v_bytes_text1('AZ09'.bytes())).str())
}
