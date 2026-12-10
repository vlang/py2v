module main

import math
import arrays

pub struct Grid {
pub mut:
	cells []int
}

fn (mut self Grid) init() {
	self.cells = [int(1), 2]
}

fn (mut self Grid) grow(n int) {
	py2v_range_stop1 := int(n)
	for _ in int(0) .. py2v_range_stop1 {
		self.cells = self.cells.map(py2v_integer_same_add1(it, it, 'comprehension_recurrence.py:7'))
	}
}

pub fn py2v_new_grid() Grid {
	mut py2v_instance := Grid{}
	py2v_instance.init()
	return py2v_instance
}

fn doubled(n int) []int {
	mut xs := [1, 3]
	py2v_range_stop2 := int(n)
	for _ in int(0) .. py2v_range_stop2 {
		xs = xs.map(py2v_integer_same_add1(it, it, 'comprehension_recurrence.py:13'))
	}
	return xs
}

fn filtered(n int) []int {
	mut xs := [1, -3, 5]
	py2v_range_stop3 := int(n)
	for _ in int(0) .. py2v_range_stop3 {
		xs = xs.filter(it + it != 0).map(int(py2v_integer_same_add1(it, it, 'comprehension_recurrence.py:20')) + 1)
	}
	return xs
}

fn appended(n int) []int {
	mut rows := [[1, 1]]
	py2v_range_stop4 := int(n)
	for _ in int(0) .. py2v_range_stop4 {
		rows << rows[rows.len - 1].map(py2v_integer_same_add1(it, it, 'comprehension_recurrence.py:27'))
	}
	return rows[rows.len - 1]
}

fn nested(n int) [][]int {
	mut grid := [[1, 2], [3, 4]]
	py2v_range_stop5 := int(n)
	for _ in int(0) .. py2v_range_stop5 {
		grid = grid.map(it.map(py2v_integer_same_add1(it, it, 'comprehension_recurrence.py:34')))
	}
	return grid
}

fn step(values []int) []int {
	return values.map(py2v_integer_same_add1(it, it, 'comprehension_recurrence.py:39'))
}

fn stepped(n int) []int {
	mut values := [1, 7]
	py2v_range_stop6 := int(n)
	for _ in int(0) .. py2v_range_stop6 {
		values = step(values)
	}
	return values
}

fn untyped(mut xs []int, py2v_n_in7 int) []int {
	mut n := py2v_n_in7
	for n > 0 {
		xs = xs.map(int(py2v_integer_same_add1(it, it, 'comprehension_recurrence.py:51')) - 1)
		n -= 1
	}
	return xs
}

fn unchanged(n int) {
	mut xs := [1, 2, 3]
	mut fs := [1.5]
	mut ws := ['a']
	py2v_range_stop8 := int(n)
	for _ in int(0) .. py2v_range_stop8 {
		xs = py2v_range_array1(0, py2v_range_bound1(xs.len), 1).map(py2v_integer_add1(xs[it], it, 'comprehension_recurrence.py:61', 'addition'))
		xs = xs.map(-it)
		xs = xs.map(it - 1)
		fs = fs.map(it + it)
		ws = ws.map(it + it)
	}
	println('${xs} ${fs} ${ws}')
}

fn reparsed(n int) []int {
	mut xs := [1, 2]
	py2v_range_stop9 := int(n)
	for _ in int(0) .. py2v_range_stop9 {
		xs = xs.map((py2v_int_base1((it + it).str(), 10, 'comprehension_recurrence.py:72') or { panic('ValueError: ' + err.msg()) }))
	}
	return xs
}

fn keep(values []int) []int {
	return values
}

fn copied(n int) []int {
	mut values := [1, 7]
	py2v_range_stop10 := int(n)
	for _ in int(0) .. py2v_range_stop10 {
		values = step(values).clone()
		values = step(values)[..]
		values = keep(step(values))
	}
	return values
}

fn hidden(py2v_n_in11 int) []int {
	mut n := py2v_n_in11
	mut xs := [0, 2]
	for n != 0 {
		xs = xs.map(it).map(py2v_integer_same_add1(if it != 0 { it } else { 1 }, if it != 0 {
			it
		} else {
			1
		}, 'comprehension_recurrence.py:92'))
		xs = xs.map(py2v_integer_add1(arrays.sum([it]) or { 0 }, arrays.max([it]) or { panic('!') }, 'comprehension_recurrence.py:93', 'addition'))
		n -= 1
	}
	return xs
}

@[noreturn]
fn py2v_integer_overflow1(site string, operation string) {
	flush_stdout()
	eprintln('py2v_integer_overflow: ${site}: ${operation} exceeds the V int range')
	exit(1)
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

@[inline]
fn py2v_range_bound1[T](value T) int {
	$if T is $int || T is bool {
		return int(value)
	} $else $if T is $sumtype {
		$for variant in T.variants {
			$if variant is $int || variant is bool {
				if value is variant {
					return int(value)
				}
			}
		}
		panic('TypeError: range needs integer bounds')
	} $else {
		$compile_error('py2v_unsupported_range_bound: range needs integer bounds')
	}
}

fn py2v_range_array1(start int, stop int, step int) []int {
	if step == 0 {
		panic('ValueError: range() arg 3 must not be zero')
	}
	mut values := []int{}
	for current := start; if step > 0 { current < stop } else { current > stop }; current += step {
		values << current
		if step > 0 {
			if u64(step) >= u64(stop) - u64(current) { break }
		} else if u64(0) - u64(step) >= u64(current) - u64(stop) {
			break
		}
	}
	return values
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
	mut grid := py2v_new_grid()
	grid.grow(3)
	println(grid.cells)
	println('${doubled(3)} ${filtered(3)} ${appended(3)} ${nested(3)} ${stepped(3)} ${untyped(mut [5], 3)}')
	unchanged(3)
	mut totals := [1, 2]
	for _ in int(0) .. int(3) {
		totals = totals.map(py2v_integer_same_add1(it, it, 'comprehension_recurrence.py:105'))
	}
	println(totals)
	println('${reparsed(3)} ${copied(3)} ${hidden(3)}')
}
