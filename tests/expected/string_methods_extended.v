module main

import strings
import pyrt

type Py2vErrorArg = bool | i64 | string

fn (arg Py2vErrorArg) str() string {
	return match arg {
		bool {
			if arg { 'True' } else { 'False' }
		}
		i64 { arg.str() }
		string { arg }
	}
}

struct Py2vErrorArgs {
	values []Py2vErrorArg
}

fn (args Py2vErrorArgs) str() string {
	mut parts := []string{cap: args.values.len}
	for value in args.values {
		if value is string {
			quote := if value.contains('\x27') && !value.contains('\x22') { '\x22' } else { '\x27' }
			escaped := value.replace('\\', '\\\\').replace('\n', '\\n').replace('\r', '\\r').replace('\t', '\\t').replace(quote, '\\' + quote)
			parts << quote + escaped + quote
		} else {
			parts << value.str()
		}
	}
	suffix := if parts.len == 1 { ',)' } else { ')' }
	return '(' + parts.join(', ') + suffix
}

struct Py2vErrorData {
	args     Py2vErrorArgs
	original ?IError
	cause    ?IError
}

fn (data Py2vErrorData) str() string {
	if data.args.values.len > 1 {
		return data.args.str()
	}
	value := data.args.values[0] or { return '' }
	return value.str()
}

struct Py2vErrorValueError {
	Error
	data Py2vErrorData
}

fn (err Py2vErrorValueError) msg() string {
	return err.data.str()
}

@[noreturn]
fn py2v_uncaught_exception1(err IError) {
	class_name := match err {
		Py2vErrorValueError { 'ValueError' }
		else { panic(err) }
	}
	message := err.msg()
	eprintln(if message == '' { class_name } else { class_name + ': ' + message })
	exit(1)
}

fn main_func_py() ! {
	s := 'hello world'
	println('Hello world')
	println('Hello World')
	lines := py2v_string_splitlines1('one\ntwo\nthree', false)
	println(pyrt.str(pyrt.box(lines)))
	tabbed := 'a\tb\tc'
	println(py2v_string_expandtabs1(tabbed, 4))
	b := 'hello'.bytes()
	println(py2v_bytes_text1(b))
	idx := (py2v_string_search_index1('hello world', 'world', 0, 9223372036854775807, false) or { return IError(Py2vErrorValueError{ data: Py2vErrorData{ args: Py2vErrorArgs{ values: [Py2vErrorArg(err.msg())] } } }) })
	println(idx)
	println('3')
	println('True')
	println('True')
	println('True')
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

fn py2v_string_expandtabs1(text string, width int) string {
	mut parts := []string{}
	mut column := 0
	for ch in text.runes() {
		if ch == 9 {
			if width > 0 {
				padding := width - column % width
				parts << ' '.repeat(padding)
				column = 0
			}
		} else {
			parts << ch.str()
			column = if ch == 10 || ch == 13 { 0 } else { column + 1 }
		}
	}
	return parts.join('')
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

fn py2v_string_search_range1(text string, start i64, end i64) (string, int, bool) {
	chars := text.runes()
	size := i64(chars.len)
	left := if start < 0 { start + size } else { start }
	right := if end < 0 { end + size } else { end }
	lo := if left < 0 { 0 } else { left }
	hi := if right < 0 {
		i64(0)
	} else if right > size {
		size
	} else {
		right
	}
	if lo > hi {
		return '', 0, false
	}
	return chars[int(lo)..int(hi)].string(), int(lo), true
}

fn py2v_string_search1(text string, needle string, start i64, end i64, method string) int {
	window, offset, valid := py2v_string_search_range1(text, start, end)
	if !valid {
		return if method == 'count' { 0 } else { -1 }
	}
	if needle == '' {
		return match method {
			'count' { window.len_utf8() + 1 }
			'rfind' { offset + window.len_utf8() }
			else { offset }
		}
	}
	if method == 'count' {
		return window.count(needle)
	}
	at := if method == 'rfind' {
		window.last_index(needle) or { return -1 }
	} else {
		window.index(needle) or { return -1 }
	}
	return offset + window[..at].len_utf8()
}

fn py2v_string_search_index1(text string, needle string, start i64, end i64, reverse bool) !int {
	position := py2v_string_search1(text, needle, start, end, if reverse { 'rfind' } else { 'find' })
	if position < 0 {
		return error('substring not found')
	}
	return position
}

fn py2v_entry1() ! {
	main_func_py()!
}

fn main() {
	py2v_entry1() or { py2v_uncaught_exception1(err) }
}
