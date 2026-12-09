module main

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

fn locate(text string, needle string, start int, stop int) {
	println(py2v_string_search1(text, needle, start, stop, 'find'))
	println(py2v_string_search1(text, needle, start, stop, 'rfind'))
	println(py2v_string_search1(text, needle, start, stop, 'count'))
	println(if py2v_string_affix_any1(text, ['É', 'a'], start, stop, false) {
		'True'
	} else {
		'False'
	})
	println(if py2v_string_affix_any1(text, ['🙂', 'x'], start, stop, true) {
		'True'
	} else {
		'False'
	})
}

fn exact_index_py(text string, needle string, offset int) ! {
	mut py2v_err_1 := ?IError(none)
	py2v_try_1: for {
		println((py2v_string_search_index1(text, needle, offset, 9223372036854775807, false) or {
			py2v_err_1 = IError(Py2vErrorValueError{ data: Py2vErrorData{ args: Py2vErrorArgs{ values: [Py2vErrorArg(err.msg())] } } })
			break py2v_try_1
		}))
		println((py2v_string_search_index1(text, needle, offset, 9223372036854775807, true) or {
			py2v_err_1 = IError(Py2vErrorValueError{ data: Py2vErrorData{ args: Py2vErrorArgs{ values: [Py2vErrorArg(err.msg())] } } })
			break py2v_try_1
		}))
		break
	}
	if py2v_raised_1 := py2v_err_1 {
		if py2v_raised_1 is Py2vErrorValueError {
			println('missing')
		} else {
			return py2v_raised_1
		}
	}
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

fn py2v_string_affix1(text string, candidate string, start i64, end i64, suffix bool) bool {
	window, _, valid := py2v_string_search_range1(text, start, end)
	if !valid {
		return false
	}
	return if suffix { window.ends_with(candidate) } else { window.starts_with(candidate) }
}

fn py2v_string_affix_any1(text string, candidates []string, start i64, end i64, suffix bool) bool {
	return candidates.any(py2v_string_affix1(text, it, start, end, suffix))
}

fn py2v_string_search_index1(text string, needle string, start i64, end i64, reverse bool) !int {
	position := py2v_string_search1(text, needle, start, end, if reverse { 'rfind' } else { 'find' })
	if position < 0 {
		return error('substring not found')
	}
	return position
}

fn py2v_entry1() ! {
	locate('Éaa🙂x', 'a', 1, -1)
	locate('Éaa🙂x', '', -99, 99)
	locate('Éaa🙂x', '', 10, 99)
	locate('Éaa🙂x', '🙂', -2, 4)
	exact_index_py('éáa', 'a', 0)!
	exact_index_py('éáa', 'b', 0)!
}

fn main() {
	py2v_entry1() or { py2v_uncaught_exception1(err) }
}
