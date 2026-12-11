module main

import arrays
import math

fn form1(n int) []int {
	mut xs := [1, 2]
	py2v_range_stop1 := int(n)
	for _ in int(0) .. py2v_range_stop1 {
		xs = xs.map((py2v_int_base1((it + it).str(), 10, 'comprehension_recurrence_text.py:8') or { panic('ValueError: ' + err.msg()) }))
	}
	return xs
}

fn form2(n int) []int {
	mut xs := [1, 2]
	py2v_range_stop2 := int(n)
	for _ in int(0) .. py2v_range_stop2 {
		xs = xs.map((py2v_int_base1('${it + it}', 10, 'comprehension_recurrence_text.py:15') or { panic('ValueError: ' + err.msg()) }))
	}
	return xs
}

fn form3(n int) []int {
	mut xs := [1, 2]
	py2v_range_stop3 := int(n)
	for _ in int(0) .. py2v_range_stop3 {
		xs = xs.map((py2v_int_base1('${it + it}', 10, 'comprehension_recurrence_text.py:22') or { panic('ValueError: ' + err.msg()) }))
	}
	return xs
}

fn form4(n int) []int {
	mut xs := [1, 2]
	py2v_range_stop4 := int(n)
	for _ in int(0) .. py2v_range_stop4 {
		xs = xs.map((py2v_int_base1('${it + it}', 10, 'comprehension_recurrence_text.py:29') or { panic('ValueError: ' + err.msg()) }))
	}
	return xs
}

fn form5(n int) []int {
	mut xs := [1, 2]
	py2v_range_stop5 := int(n)
	for _ in int(0) .. py2v_range_stop5 {
		xs = xs.map((py2v_int_base1('${it + it}', 10, 'comprehension_recurrence_text.py:36') or { panic('ValueError: ' + err.msg()) }))
	}
	return xs
}

fn form6(n int) []int {
	mut xs := [1, 2]
	py2v_range_stop6 := int(n)
	for _ in int(0) .. py2v_range_stop6 {
		xs = xs.map((py2v_int_base1('${it + it}', 10, 'comprehension_recurrence_text.py:43') or { panic('ValueError: ' + err.msg()) }))
	}
	return xs
}

fn form7(n int) []int {
	mut xs := [1, 2]
	py2v_range_stop7 := int(n)
	for _ in int(0) .. py2v_range_stop7 {
		xs = xs.map((py2v_int_base1('${it + it}', 10, 'comprehension_recurrence_text.py:50') or { panic('ValueError: ' + err.msg()) }))
	}
	return xs
}

fn form8(n int) []int {
	mut xs := [1, 2]
	py2v_range_stop8 := int(n)
	for _ in int(0) .. py2v_range_stop8 {
		xs = xs.map((arrays.max([it + it, 1]) or { panic('!') }) + 1)
	}
	return xs
}

fn form9(n int) []int {
	mut xs := [1, 2]
	py2v_range_stop9 := int(n)
	for _ in int(0) .. py2v_range_stop9 {
		xs = xs.map(([it + it]).str().len_utf8())
	}
	return xs
}

fn form10(n int) []int {
	mut xs := [1, 2]
	py2v_range_stop10 := int(n)
	for _ in int(0) .. py2v_range_stop10 {
		xs = xs.map(py2v_int_tuple_text1([it + it, 1]).len_utf8())
	}
	return xs
}

fn form11(n int) []int {
	mut xs := [1, 2]
	py2v_range_stop11 := int(n)
	for _ in int(0) .. py2v_range_stop11 {
		xs = xs.map((py2v_int_base1((arrays.max([it + it, 1]) or { panic('!') }).str(), 10, 'comprehension_recurrence_text.py:78') or { panic('ValueError: ' + err.msg()) }))
	}
	return xs
}

fn form12(n int) []int {
	mut xs := [1, 2]
	py2v_range_stop12 := int(n)
	for _ in int(0) .. py2v_range_stop12 {
		xs = xs.map(math.abs(it + it))
	}
	return xs
}

fn form13(n int) []int {
	mut xs := [1, 2]
	py2v_range_stop13 := int(n)
	for _ in int(0) .. py2v_range_stop13 {
		xs = xs.map(math.modulo_floored[int](int(py2v_integer_same_add1(it, it, 'comprehension_recurrence_text.py:92')), 7))
	}
	return xs
}

fn form14(n int) []int {
	mut xs := [1, 2]
	py2v_range_stop14 := int(n)
	for _ in int(0) .. py2v_range_stop14 {
		xs = xs.map(-(py2v_integer_same_add1(it, it, 'comprehension_recurrence_text.py:99')))
	}
	return xs
}

fn form15(n int) []int {
	mut xs := [1, 2]
	py2v_range_stop15 := int(n)
	for _ in int(0) .. py2v_range_stop15 {
		xs = xs.map((if it != 0 {
			py2v_integer_same_add1(it, it, 'comprehension_recurrence_text.py:106')
		} else {
			1
		}) + 1)
	}
	return xs
}

fn mixed(n int) []int {
	mut xs := [1]
	py2v_range_stop16 := int(n)
	for _ in int(0) .. py2v_range_stop16 {
		xs = xs.map(py2v_integer_same_add1(arrays.sum([it]) or { 0 }, it, 'comprehension_recurrence_text.py:113'))
	}
	return xs
}

@[noreturn]
fn py2v_integer_overflow1(site string, operation string) {
	flush_stdout()
	eprintln('py2v_integer_overflow: ${site}: ${operation} exceeds the V int range')
	exit(1)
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

fn py2v_int_tuple_text1[T](values T) string {
	mut items := []string{cap: values.len}
	for value in values {
		items << value.str()
	}
	trailing := if values.len == 1 { ',' } else { '' }
	return '(' + items.join(', ') + trailing + ')'
}

@[inline]
fn py2v_integer_add1(a int, b int, site string, operation string) int {
	max := int(9223372036854775807)
	min := -max - 1
	if (b > 0 && a > max - b) || (b < 0 && a < min - b) { py2v_integer_overflow1(site, operation) }
	return a + b
}

fn py2v_integer_same_add1[T](a T, b T, site string) T {
	$if T is $int && T !is u64 {
		value := py2v_integer_add1(int(a), int(b), site, 'addition')
		if value < int(math.minof[T]()) || value > int(math.maxof[T]()) {
			py2v_integer_overflow1(site, 'integer narrowing')
		}
		return T(value)
	} $else {
		return a + b
	}
}

fn main() {
	println('${form1(2)} ${form2(2)} ${form3(2)} ${form4(2)} ${form5(2)}')
	println('${form6(2)} ${form7(2)} ${form8(2)} ${form9(2)} ${form10(2)}')
	println('${form11(2)} ${form12(2)} ${form13(2)} ${form14(2)} ${form15(2)}')
	println(mixed(3))
}
