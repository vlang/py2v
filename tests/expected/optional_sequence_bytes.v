module main

import strings

fn encoded(text string) ?[]u8 {
	return if text != '' { text.bytes() } else { none }
}

fn show(data ?[]u8) {
	if data != none {
		println((py2v_optional_bytes_text1(data)).str() + ' ' + ('<${py2v_optional_bytes_text1(data)}>').str() + ' ' + (py2v_optional_bytes_text1(data)).str())
	} else {
		println('no data')
	}
	println((py2v_optional_bytes_text1(data)).str() + ' ' + ('[${py2v_optional_bytes_text1(data)}]').str() + ' ' + ('${py2v_optional_bytes_text1(data)}').str() + ' ' + ('${py2v_optional_bytes_text1(data)}').str())
	println('${py2v_optional_bytes_text1(data)} ${py2v_optional_bytes_text1(data)}')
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
		return if v := value { py2v_bytes_text1(v) } else { 'None' }
	} $else {
		return py2v_bytes_text1(value)
	}
}

fn py2v_optional_repr1[T](value T) string {
	$if T is $option {
		return if v := value { py2v_optional_repr1(v) } else { 'None' }
	} $else $if T is $pointer {
		return py2v_optional_repr1(*value)
	} $else $if T is $array {
		mut items := []string{cap: value.len}
		for item in value {
			items << py2v_optional_repr1(item)
		}
		return '[' + items.join(', ') + ']'
	} $else $if T is $map {
		mut items := []string{cap: value.len}
		for key, item in value {
			items << py2v_optional_repr1(key) + ': ' + py2v_optional_repr1(item)
		}
		return '{' + items.join(', ') + '}'
	} $else $if T is bool {
		return if value { 'True' } else { 'False' }
	} $else $if T is $float {
		return py2v_float_text1(value)
	} $else $if T is string {
		return py2v_quoted_text1(value)
	} $else {
		$for method in T.methods {
			$if method.name == 'py2v_dunder_repr' {
				return value.py2v_dunder_repr()
			}
		}
		$if T is $struct {
			flush_stdout()
			eprintln('py2v unsupported: default Python object representation requires runtime identity')
			exit(1)
		}
		return value.str()
	}
}

fn main() {
	show([u8(0x69), 0x74, 0x27, 0x73, 0x0a])
	show([]u8{})
	show(none)
	println((py2v_optional_bytes_text1(encoded('ab'))).str() + ' ' + (py2v_optional_bytes_text1(encoded(''))).str() + ' ' + ('${py2v_optional_bytes_text1(encoded('ab'))}').str())
	println((py2v_optional_bytes_text1(encoded('ab'))).str() + ' ' + (py2v_optional_bytes_text1(encoded(''))).str() + ' ' + (py2v_optional_bytes_text1(encoded('ab'))).str())
	println(('(' + [py2v_optional_bytes_text1(encoded('ab')), py2v_optional_repr1(1)].join(', ') + ')').str() + ' ' + ('(' + [
		py2v_optional_bytes_text1(encoded('')),
		py2v_optional_repr1(2),
	].join(', ') + ')').str())
}
