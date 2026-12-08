module main

import pyrt
import math
import math.big as py2v_big

// TODO(py2v): 1 except handler(s) need a V Result equivalent:
//   except KeyError (1 stmt)

const digits = map[string]int{
	'black': 0
	'blue':  6
}

pub struct Tally {
pub mut:
	hits int
}

fn (mut self Tally) init() {
	self.hits = 0
}

fn (self Tally) plus(n int) int {
	return self.hits + n
}

pub fn py2v_new_tally() Tally {
	mut py2v_instance := Tally{}
	py2v_instance.init()
	return py2v_instance
}

fn fill(mut row map[string]int) {
	row['seen'] = 1
}

fn put(mut table map[string]int, value int) int {
	table['b'] = value
	return value
}

fn read_digits_py(colors []string) !string {
	mut number := ''
	for color in colors {
		if (color !in digits) {
			return IError(pyrt.exception('ValueError', [pyrt.box(color)]))
		}
		number = number + (py2v_map_get1[string, int](digits, color)).str()
	}
	return number
}

// py2v_format1 formats x as Python's format(x, spec) does, from the spec fields
// py2v parsed: fill, align ('' for the default), sign, the 0 flag, width,
// grouping separator, precision (-1 when absent) and type.
fn py2v_format1[T](x T, fill string, align string, sign string, zero bool, width int, group string, prec int, typ string) string {
	mut body := ''
	mut numeric := true
	$if T is rune {
		numeric = false
		body = if prec == 0 { '' } else { x.str() }
	} $else $if T is $int {
		if typ in ['e', 'E', 'f', 'F', 'g', 'G', '%'] {
			body = py2v_format_float1(f64(x), sign, prec, typ)
		} else {
			mut neg := false
			mut mag := u64(0)
			$if T is u64 {
				mag = x
			} $else {
				v := i64(x)
				neg = v < 0
				mag = if neg { u64(-(v + 1)) + 1 } else { u64(v) }
			}
			body = if neg {
				'-'
			} else if sign == '-' {
				''
			} else {
				sign
			}
			body += mag.str()
		}
	} $else $if T is $float {
		if typ !in ['e', 'E', 'f', 'F', 'g', 'G', '%'] {
			return '${x}'
		}
		body = py2v_format_float1(f64(x), sign, prec, typ)
	} $else $if T is string {
		numeric = false
		body = if prec >= 0 { x.runes()#[..prec].string() } else { x }
	} $else {
		return '${x}'
	}
	if group != '' {
		i := if body[0] in [`+`, `-`, ` `] { 1 } else { 0 }
		mut j := i
		for j < body.len && body[j].is_digit() {
			j++
		}
		mut digits := body[i..j]
		mut grouped := ''
		for digits.len > 3 {
			grouped = group + digits[digits.len - 3..] + grouped
			digits = digits[..digits.len - 3]
		}
		body = body[..i] + digits + grouped + body[j..]
	}
	pad := width - body.runes().len
	a := if align != '' {
		align
	} else if !numeric {
		'<'
	} else if zero {
		'='
	} else {
		'>'
	}
	f := if fill != '' {
		fill
	} else if zero {
		'0'
	} else {
		' '
	}
	return match a {
		'<' { body + f.repeat(pad) }
		'^' { f.repeat(pad / 2) + body + f.repeat(pad - pad / 2) }
		'=' {
			s := if body[0] in [`+`, `-`, ` `] { body[..1] } else { '' }
			s + f.repeat(pad) + body[s.len..]
		}
		else { f.repeat(pad) + body }
	}
}

// Round the exact binary64 decimal expansion to the requested number of places.
fn py2v_format_float1(x f64, sign string, prec int, typ string) string {
	value := if typ == '%' { x * 100.0 } else { x }
	bits := math.f64_bits(value)
	biased := int((bits >> 52) & 0x7ff)
	fraction := bits & 0x000f_ffff_ffff_ffff
	negative := bits >> 63 != 0 && !(biased == 0x7ff && fraction != 0)
	prefix := if negative {
		'-'
	} else if sign != '-' {
		sign
	} else {
		''
	}
	suffix := if typ == '%' { '%' } else { '' }
	upper := typ in ['E', 'F', 'G']
	if biased == 0x7ff {
		word := if fraction == 0 { 'inf' } else { 'nan' }
		return prefix + (if upper { word.to_upper() } else { word }) + suffix
	}
	mut digits := '0'
	mut scale := 0
	if value != 0.0 {
		mantissa := py2v_big.integer_from_u64(if biased == 0 {
			fraction
		} else {
			fraction | (u64(1) << 52)
		})
		unit := if biased == 0 { -1074 } else { biased - 1075 }
		if unit >= 0 {
			digits = mantissa.left_shift(u32(unit)).str()
		} else {
			scale = -unit
			digits = (mantissa * py2v_big.integer_from_int(5).pow(u32(scale))).str()
		}
	}
	p := if prec >= 0 { prec } else { 6 }
	if typ in ['f', 'F', '%'] {
		fixed := py2v_format_round1(digits, digits.len - scale + p)
		return prefix + py2v_format_point1(fixed, fixed.len - p) + suffix
	}
	general := typ in ['g', 'G']
	significant := if general && p == 0 {
		1
	} else if general {
		p
	} else {
		p + 1
	}
	mut exponent := digits.len - scale - 1
	mut rounded := py2v_format_round1(digits, significant)
	if rounded.len > significant {
		exponent++
		rounded = rounded[..significant]
	}
	if general && exponent >= -4 && exponent < significant {
		return prefix + py2v_format_trim1(py2v_format_point1(rounded, exponent + 1))
	}
	mantissa := py2v_format_point1(rounded, 1)
	marker := if upper { 'E' } else { 'e' }
	exp_sign := if exponent < 0 { '-' } else { '+' }
	exp_digits := (if exponent < 0 { -exponent } else { exponent }).str()
	return prefix + (if general { py2v_format_trim1(mantissa) } else { mantissa }) +
		marker + exp_sign + '0'.repeat(2 - exp_digits.len) + exp_digits
}

fn py2v_format_round1(digits string, keep int) string {
	if keep >= digits.len {
		return digits + '0'.repeat(keep - digits.len)
	}
	if keep < 0 {
		return '0'
	}
	kept := if keep == 0 { '0' } else { digits[..keep] }
	next := digits[keep]
	odd := (kept[kept.len - 1] - 48) % 2 != 0
	if next > 53 || (next == 53 && (odd || digits[keep + 1..].trim_left('0') != '')) {
		integer := py2v_big.integer_from_string(kept) or { panic(err) }
		return (integer + py2v_big.integer_from_int(1)).str()
	}
	return kept
}

fn py2v_format_point1(digits string, point int) string {
	if point <= 0 {
		return '0.' + '0'.repeat(-point) + digits
	}
	if point >= digits.len {
		return digits + '0'.repeat(point - digits.len)
	}
	return digits[..point] + '.' + digits[point..]
}

fn py2v_format_trim1(value string) string {
	return if value.contains('.') { value.trim_right('0').trim_right('.') } else { value }
}

fn py2v_map_key1[K, V](m map[K]V, key K) K {
	if key !in m { pyrt.fail(pyrt.key_error(pyrt.box(key))) }
	return key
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

fn py2v_map_get1[K, V](m map[K]V, key K) V {
	return m[key] or { pyrt.fail(pyrt.key_error(pyrt.box(key))) }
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

fn py2v_integer_sum1[T](items []T, start int, site string) int {
	$if (T is $int && T !is u64) || T is bool {
		mut total := start
		for item in items { total = py2v_integer_add1(total, int(item), site, 'sum') }
		return total
	} $else {
		$compile_error('py2v_unsupported_integer_sum: expected native integer elements')
	}
}

fn py2v_list_pop_checked1[T](mut items []T, index int) !T {
	position := if index < 0 { items.len + index } else { index }
	if position < 0 || position >= items.len {
		message := if items.len == 0 { 'pop from empty list' } else { 'pop index out of range' }
		return error(message)
	}
	value := items[position]
	items.delete(position)
	return value
}

fn py2v_entry1() ! {
	words := ['to', 'be', 'or', 'not', 'to', 'be']
	mut counts := map[string]int{}
	for word in words {
		if (word !in counts) {
			counts[word] = 0
		}
		counts[py2v_map_key1(counts, word)] = py2v_integer_add1(counts[py2v_map_key1(counts, word)], 1, 'keyerror_present.py:18', 'addition')
	}
	mut total := 0
	for word in words {
		py2v_old1 := total
		py2v_aug_result2 := py2v_integer_add1(py2v_old1, int(py2v_integer_mul1(py2v_map_get1[string, int](counts, word), py2v_map_get1[string, int](counts, word), 'keyerror_present.py:21', 'multiplication')), 'keyerror_present.py:21', 'addition')
		total = py2v_aug_result2
	}
	println(counts.str() + ' ' + total.str() + ' ' + (words.map(py2v_map_get1[string, int](counts, it))).str() + ' ' + ('${py2v_format1(py2v_map_get1[string, int](counts, 'to'), '', '>', '', false, 3, '', -1, '')}|${py2v_map_get1[string, int](counts, 'be')}').str())
	codes := {
		97: 'a'
		98: 'b'
	}
	println(('abba'.split('').map(py2v_map_get1[int, string](codes, int(it.runes()[0]))).join('')).str() + ' ' + (py2v_map_get1[int, string](codes, int('a'.runes()[0])).to_upper()).str())
	rows := map[string]map[string]int{
		'x': {
			'n': 3
		}
		'y': {
			'n': 4
		}
	}
	for name in ['x', 'y'] {
		fill(mut rows[py2v_map_key1(rows, name)])
		mut row := rows[py2v_map_key1(rows, name)]
		mut py2v_container3 := &row
		py2v_index4 := py2v_map_key1(*py2v_container3, 'n')
		py2v_old5 := (*py2v_container3)[py2v_index4]
		py2v_aug_result6 := py2v_integer_add1(py2v_old5, py2v_map_get1[string, int](rows[py2v_map_key1(rows, name)], 'n'), 'keyerror_present.py:29', 'addition')
		(*py2v_container3)[py2v_index4] = py2v_aug_result6
	}
	println(rows.str() + ' ' + (if py2v_map_get1[string, int](rows[py2v_map_key1(rows, 'x')], 'n') < py2v_map_get1[string, int](rows[py2v_map_key1(rows, 'y')], 'n') {
		'True'
	} else {
		'False'
	}).str())
	mut paths := map[int]&pyrt.ListRef[int]{
		0: pyrt.list_ref[int]([]int{})
		1: pyrt.list_ref[int]([0])
	}
	for step in int(0) .. int(4) {
		paths[py2v_map_key1(paths, math.modulo_floored[int](step, 2))].items << step
	}
	mut first := paths[py2v_map_key1(paths, 0)]
	first.items << 100
	println((paths[py2v_map_key1(paths, 0)].items.str()).str() + ' ' + (paths[py2v_map_key1(paths, 1)].items.len).str() + ' ' + (paths[py2v_map_key1(paths, 1)].items[paths[py2v_map_key1(paths, 1)].items.len - 1]).str() + ' ' + (py2v_integer_sum1(paths[py2v_map_key1(paths, 0)].items, 0, 'keyerror_present.py:36')).str() + ' ' + (py2v_list_pop_checked1[int](mut paths[py2v_map_key1(paths, 1)].items, -1) or { return pyrt.raise('IndexError', err.msg()) }).str() + ' ' + (paths[py2v_map_key1(paths, 1)].items.str()).str())
	tallies := map[string]Tally{
		't': py2v_new_tally()
	}
	mut acc := 0
	for _ in int(0) .. int(3) {
		acc = py2v_integer_add1(tallies[py2v_map_key1(tallies, 't')].plus(acc), 1, 'keyerror_present.py:40', 'addition')
	}
	println(acc.str() + ' ' + (tallies[py2v_map_key1(tallies, 't')].hits).str())
	flags := map[bool]string{
		true:  'yes'
		false: 'no'
	}
	println('${py2v_map_get1[bool, string](flags, total > 0)} ${py2v_map_get1[bool, string](flags, total < 0)}')
	mut order := map[string]int{
		'a': 1
		'b': 2
	}
	println(put(mut order, order['a'] + 10) + order['b'])
	println(put(mut order, (order['a'] or { 0 }) + 20) + order['b'])
	// except handlers are not translated: see the TODO(py2v) note above
	//   except KeyError: 1 statement(s) need an `or { ... }` equivalent
	println(read_digits_py(['black', 'blue'])!)
}

fn main() {
	py2v_entry1() or { pyrt.fail(err) }
}
