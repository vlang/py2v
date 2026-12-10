module main

import pyrt

fn position_py(text string, sep string, key string) !int {
	parts := text.split(',')
	where := (py2v_string_search_index1(text, sep, 0, 9223372036854775807, false) or { return pyrt.raise('ValueError', err.msg()) })
	return py2v_dynamic_list_index1(parts, key)! + where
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

fn py2v_dynamic_list_index1[T, U](items T, needle U) !int {
	return pyrt.to_int(pyrt.call_method(pyrt.box(items), 'index', [pyrt.box(needle)])!)
}

fn main() {
	for key in ['b', 'z'] {
		mut py2v_err_2 := ?IError(none)
		py2v_try_2: for {
			println(position_py('a,b', ',', key) or {
				py2v_err_2 = err
				break py2v_try_2
			})
			break
		}
		if py2v_raised_2 := py2v_err_2 {
			if pyrt.caught(py2v_raised_2, 'ValueError') != none {
				println('missing ${key}')
			} else {
				pyrt.fail(py2v_raised_2)
			}
		}
	}
	mut py2v_err_1 := ?IError(none)
	py2v_try_1: for {
		println(position_py('ab', ';', 'a') or {
			py2v_err_1 = err
			break py2v_try_1
		})
		break
	}
	if py2v_raised_1 := py2v_err_1 {
		if error := pyrt.caught(py2v_raised_1, 'ValueError') {
			println('no separator: ${error}')
		} else {
			pyrt.fail(py2v_raised_1)
		}
	}
}
