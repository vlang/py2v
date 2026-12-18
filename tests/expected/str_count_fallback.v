module main

import math

pub struct Tally {
pub mut:
	base int
}

fn (mut self Tally) init(base int) {
	self.base = base
}

fn (self Tally) count() int {
	return self.base + 1
}

pub fn py2v_new_tally(base int) Tally {
	mut py2v_instance := Tally{}
	py2v_instance.init(base)
	return py2v_instance
}

pub struct Span {
pub mut:
	width int
}

fn (mut self Span) init(width int) {
	self.width = width
}

fn (self Span) count(a int, b int) int {
	return int(py2v_integer_mul1(self.width, a, 'str_count_fallback.py:17', 'multiplication')) - b
}

pub fn py2v_new_span(width int) Span {
	mut py2v_instance := Span{}
	py2v_instance.init(width)
	return py2v_instance
}

fn main_func() {
	println('banana'.count('an'))
	println(py2v_string_search1('banana', 'a', 2, 5, 'count'))
	println(py2v_string_search1('café', '', 0, 9223372036854775807, 'count'))
	println('ababa'.count('aba'))
	println([1, 2, 1, 3].count(it == 1))
	word := 'café au lait'
	println(py2v_string_search1(word, 'a', -6, 9223372036854775807, 'count'))
	println(py2v_string_search1(word, 'a', 0, 4, 'count'))
	println(py2v_string_search1(word, 'é', 1, 9223372036854775807, 'count'))
	flag := true
	println((py2v_string_search1('banana', 'a', py2v_slice_bound1(flag), 9223372036854775807, 'count')).str() + ' ' + (py2v_string_search1('banana', 'a', py2v_slice_bound1(if flag {
		true
	} else {
		false
	}), 9223372036854775807, 'count')).str())
	println((py2v_string_search1('aab', 'a', py2v_slice_bound1([flag, false].any(it)), 9223372036854775807, 'count')).str() + ' ' + (py2v_string_search1('aab', 'a', py2v_slice_bound1([
		false,
		false,
	].any(it)), 9223372036854775807, 'count')).str())
	empty := ''
	println(py2v_string_search1(word, empty, 0, 9223372036854775807, 'count'))
	println(py2v_new_tally(4).count())
	println(py2v_new_span(3).count(5, 2))
	tally := py2v_new_tally(1)
	println(tally.count())
	println(int(math.floor(f64(2.5))))
}

@[noreturn]
fn py2v_integer_overflow1(site string, operation string) {
	flush_stdout()
	eprintln('py2v_integer_overflow: ${site}: ${operation} exceeds the V int range')
	exit(1)
}

@[inline]
fn py2v_integer_mul1(a int, b int, site string, operation string) int {
	max := int(9223372036854775807)
	min := -max - 1
	if (a > 0 && ((b > 0 && a > max / b) || b < min / a)) || (a < 0 && ((b > 0 && a < min / b) || (b < 0 && a < max / b))) {
		py2v_integer_overflow1(site, operation)
	}
	return a * b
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

fn py2v_slice_bound1[T](value T) i64 {
	$if T is bool {
		return if value { i64(1) } else { i64(0) }
	} $else $if T is u64 {
		return if value > u64(9223372036854775807) { i64(9223372036854775807) } else { i64(value) }
	} $else $if T is $int {
		return i64(value)
	} $else {
		$compile_error('py2v_unsupported_slice_bound: integer slice bound required')
	}
}

fn main() {
	main_func()
}
