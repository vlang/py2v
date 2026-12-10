module main

import math
import arrays

fn elements(highs []int, lows []int, halves []int) {
	println('${highs.map(it + 1)} ${lows.map(it - 1)}')
	println('${lows.map(-it)} ${lows.map(math.abs(it))} ${highs.map(math.abs(it))}')
	println((halves.map(py2v_integer_mul1(it, 2, 'comprehension_integer_ends.py:4', 'multiplication'))).str() + ' ' + (halves.map(py2v_integer_mul1(it, -2, 'comprehension_integer_ends.py:4', 'multiplication'))).str() + ' ' + (highs.map(-it - 1)).str())
}

fn filters(highs []int, lows []int, halves []int) {
	println('${highs.filter(it + 1 > 0)} ${lows.filter(it - 1 < 0)}')
	println('${lows.filter(-it > 0)} ${lows.filter(math.abs(it) > 0)}')
	println(halves.filter(py2v_integer_mul1(it, 2, 'comprehension_integer_ends.py:10', 'multiplication') > 0))
}

fn generators(highs []int, lows []int, halves []int) {
	println((py2v_integer_inferred_sum1(highs.filter(it != 0).map(it + 1), 0, 'comprehension_integer_ends.py:14')).str() + ' ' + (arrays.min(lows.map(it - 1)) or { panic('!') }).str() + ' ' + (arrays.max(lows.map(-it)) or { panic('!') }).str())
	println((if lows.map(math.abs(it) == i64(9223372036854775807)).any(it) {
		'True'
	} else {
		'False'
	}).str() + ' ' + (py2v_integer_inferred_sum1(halves.map(py2v_integer_mul1(it, 2, 'comprehension_integer_ends.py:15', 'multiplication')), 0, 'comprehension_integer_ends.py:15')).str())
	println((if lows.map(it - 1 < 0).all(it) { 'True' } else { 'False' }).str() + ' ' + (arrays.max(highs.map(math.abs(it))) or { panic('!') }).str())
}

fn loops(highs []int, lows []int, ones []int) {
	mut py2v_comp1 := []int{}
	py2v_zip_first1 := highs
	py2v_zip_second2 := ones
	py2v_zip_len3 := if py2v_zip_first1.len < py2v_zip_second2.len {
		py2v_zip_first1.len
	} else {
		py2v_zip_second2.len
	}
	for py2v_zip_index4 in 0 .. py2v_zip_len3 {
		a := py2v_zip_first1[py2v_zip_index4]
		b := py2v_zip_second2[py2v_zip_index4]
		py2v_comp1 << a + b
	}
	mut py2v_comp2 := []int{}
	py2v_zip_first5 := lows
	py2v_zip_second6 := ones
	py2v_zip_len7 := if py2v_zip_first5.len < py2v_zip_second6.len {
		py2v_zip_first5.len
	} else {
		py2v_zip_second6.len
	}
	for py2v_zip_index8 in 0 .. py2v_zip_len7 {
		a := py2v_zip_first5[py2v_zip_index8]
		b := py2v_zip_second6[py2v_zip_index8]
		py2v_comp2 << a - b
	}
	println('${py2v_comp1} ${py2v_comp2}')
	mut py2v_comp3 := []int{}
	for i, v_ in highs {
		py2v_comp3 << i + v_
	}
	mut py2v_comp4 := []int{}
	for i, v_ in lows {
		py2v_comp4 << -v_ + i
	}
	println('${py2v_comp3} ${py2v_comp4}')
	mut py2v_comp5 := map[int]int{}
	for i, v_ in highs {
		py2v_comp5[i] = v_ + 1
	}
	mut py2v_comp6 := map[int]int{}
	for i, v_ in lows {
		py2v_comp6[i] = math.abs(v_)
	}
	println('${py2v_comp5} ${py2v_comp6}')
	mut py2v_comp7 := []int{}
	for v_ in highs {
		for w in ones {
			py2v_comp7 << v_ + w
		}
	}
	println(py2v_comp7)
}

fn nested(rows [][]int) {
	println('${rows.map(it.map(it - 1))} ${rows.map(it.map(math.abs(it)))}')
	println(rows.map(py2v_integer_inferred_sum1(it.map(int(math.divide_floored[int](it, 2).quot)), 0, 'comprehension_integer_ends.py:28')))
}

fn proven(values []int, words []string) {
	println('${values.map(int(it & 255) * 3)} ${values.map(int(it & 65535) + 1)}')
	println((words.map(it.len_utf8() + 1)).str() + ' ' + ([]int{len: 4, init: index}.map(py2v_integer_mul1(it, 2, 'comprehension_integer_ends.py:33', 'multiplication'))).str())
}

fn number(text string) int {
	return py2v_int_base1(text, 10, 'comprehension_integer_ends.py:37') or { panic('ValueError: ' + err.msg()) }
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

@[inline]
fn py2v_integer_add1(a int, b int, site string, operation string) int {
	max := int(9223372036854775807)
	min := -max - 1
	if (b > 0 && a > max - b) || (b < 0 && a < min - b) { py2v_integer_overflow1(site, operation) }
	return a + b
}

fn py2v_integer_sum1[T](items []T, start int, site string) int {
	$if (T is $int && T !is u64) || T is bool {
		mut total := start
		for item in items { total = py2v_integer_add1(total, int(item), site, 'sum') }
		return total
	} $else {
		$compile_error('py2v_unsupported_integer_sum: expected native integer elements')
	}
}

fn py2v_integer_inferred_sum1[T](items []T, start int, site string) T {
	$if T is u64 {
		$compile_error('py2v_unsupported_wide_integer: sum may exceed u64')
	} $else $if T is $int {
		value := py2v_integer_sum1(items, start, site)
		if value < int(math.minof[T]()) || value > int(math.maxof[T]()) {
			py2v_integer_overflow1(site, 'integer narrowing')
		}
		return T(value)
	} $else $if T is $float {
		$compile_error('py2v_unsupported_unproven_float_sum: Python element types are not proven')
	} $else {
		$compile_error('py2v_unsupported_integer_sum: expected native integer elements')
	}
}

fn py2v_int_base1(value string, requested_base int, site string) !int {
	if requested_base != 0 && (requested_base < 2 || requested_base > 36) {
		return error('int() base must be >= 2 and <= 36, or 0')
	}
	mut normalized := []u8{cap: value.len}
	for ch in value.runes() {
		if ch < 128 {
			normalized << u8(ch)
		} else if ch in [0x85, 0xa0, 0x1680, 0x2028, 0x2029, 0x202f, 0x205f, 0x3000] || (ch >= 0x2000 && ch <= 0x200a) {
			normalized << ` `
		} else {
			// Unicode decimal digit groups start at zero and contain ten runes.
			mut digit := u8(`?`)
			for zero in [0x660, 0x6f0, 0x7c0, 0x966, 0x9e6, 0xa66, 0xae6, 0xb66, 0xbe6, 0xc66,
				0xce6, 0xd66, 0xde6, 0xe50, 0xed0, 0xf20, 0x1040, 0x1090, 0x17e0, 0x1810, 0x1946,
				0x19d0, 0x1a80, 0x1a90, 0x1b50, 0x1bb0, 0x1c40, 0x1c50, 0xa620, 0xa8d0, 0xa900,
				0xa9d0, 0xa9f0, 0xaa50, 0xabf0, 0xff10, 0x104a0, 0x10d30, 0x10d40, 0x11066, 0x110f0,
				0x11136, 0x111d0, 0x112f0, 0x11450, 0x114d0, 0x11650, 0x116c0, 0x116d0, 0x116da,
				0x11730, 0x118e0, 0x11950, 0x11bf0, 0x11c50, 0x11d50, 0x11da0, 0x11de0, 0x11f50,
				0x16130, 0x16a60, 0x16ac0, 0x16b50, 0x16d70, 0x1ccf0, 0x1d7ce, 0x1d7d8, 0x1d7e2,
				0x1d7ec, 0x1d7f6, 0x1e140, 0x1e2f0, 0x1e4f0, 0x1e5f1, 0x1e950, 0x1fbf0]! {
				if int(ch) >= zero && int(ch) <= zero + 9 {
					digit = u8(int(ch) - zero) + `0`
					break
				}
			}
			normalized << digit
		}
	}
	text := normalized.bytestr().trim(' \t\n\r\u000b\u000c')
	if text == '' {
		return error('invalid literal for int()')
	}
	negative := text[0] == `-`
	mut start := if negative || text[0] == `+` { 1 } else { 0 }
	mut base := if requested_base == 0 { 10 } else { requested_base }
	mut zero_only := requested_base == 0 && start < text.len && text[start] == `0`
	if start < text.len - 1 && text[start] == `0` {
		prefix_base := match text[start + 1] | 32 {
			`b` { 2 }
			`o` { 8 }
			`x` { 16 }
			else { 0 }
		}
		if prefix_base != 0 && (requested_base == 0 || requested_base == prefix_base) {
			base = prefix_base
			zero_only = false
			start += 2
			if start < text.len && text[start] == `_` {
				start++
			}
		}
	}
	limit := (u64(1) << 63) - u64(!negative)
	mut magnitude := u64(0)
	mut overflow := false
	mut need_digit := true
	radix := u64(base)
	for i in start .. text.len {
		ch := text[i]
		if ch == `_` && !need_digit {
			need_digit = true
			continue
		}
		digit := match ch {
			`0`...`9` { int(ch - `0`) }
			`a`...`z` { int(ch - `a`) + 10 }
			`A`...`Z` { int(ch - `A`) + 10 }
			else { base }
		}
		if digit >= base || (zero_only && digit != 0) {
			return error('invalid literal for int()')
		}
		need_digit = false
		if !overflow {
			overflow = magnitude > (limit - u64(digit)) / radix
			if !overflow {
				magnitude = magnitude * radix + u64(digit)
			}
		}
	}
	if need_digit {
		return error('invalid literal for int()')
	}
	if overflow {
		py2v_integer_overflow1(site, 'integer parsing')
	}
	if magnitude == 0 {
		return 0
	}
	return if negative { -int(magnitude - 1) - 1 } else { int(magnitude) }
}

fn main() {
	high := number('9223372036854775807')
	highs := [high - 1, 0]
	lows := [-high, 0]
	halves := [math.divide_floored[int](high, 2).quot, -(math.divide_floored[int](high, 2).quot)]
	elements(highs, lows, halves)
	filters(highs, lows, halves)
	generators(highs, lows, halves)
	loops([high - 1], [-high], [1])
	nested([[high, -high], [0]])
	proven([high, -1, 256], ['', 'ab'])
}
