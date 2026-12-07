module main

import pyrt
import math
import math.big as py2v_big
import strconv
import arrays

fn rows(n int) []&pyrt.ListRef[int] {
	mut first := pyrt.list_ref[int]([0].repeat(n))
	second := pyrt.list_ref[int]([1].repeat(n))
	first.items[0] = 7
	return [first, second]
}

fn part(x f64) int {
	return int(math.round_to_even(f64(x)))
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

fn py2v_round_float1(x f64, digits int) f64 {
	if math.is_nan(x) || math.is_inf(x, 0) || digits > 323 {
		return x
	}
	scale := math.pow(10, digits)
	y := x * scale
	if digits >= 0 && digits <= 22 && math.abs(y) < 4503599627370496.0
		&& math.abs(y - math.floor(y) - 0.5) > math.abs(y) * 1e-15 {
		return math.round_to_even(y) / scale // far from a tie: rounding y rounds x * 10 ** n
	}
	if digits >= 0 {
		return py2v_format_float1(x, '-', digits, 'f').f64()
	}
	places := if digits < -330 { -330 } else { digits }
	exact := py2v_format_float1(math.abs(x), '-', 1074, 'f')
	point := exact.index('.') or { exact.len }
	kept := py2v_format_round1(exact.replace('.', ''), point + places)
	sign := if math.signbit(x) { '-' } else { '' }
	return (sign + kept + '0'.repeat(-places)).f64()
}

fn py2v_float_text1[T](value T) string {
	$if T is $float {
		scientific := strconv.f64_to_str(f64(value), 16)
		marker := scientific.index('e') or { return scientific.trim_left('+') }
		exponent := scientific[marker + 1..].int()
		if exponent < -4 || exponent >= 16 {
			return scientific
		}
		sign := if scientific.starts_with('-') { '-' } else { '' }
		digits := scientific[sign.len..marker].replace('.', '')
		point := exponent + 1
		if point <= 0 {
			return sign + '0.' + '0'.repeat(-point) + digits
		}
		if point >= digits.len {
			return sign + digits + '0'.repeat(point - digits.len) + '.0'
		}
		return sign + digits[..point] + '.' + digits[point..]
	} $else {
		return value.str()
	}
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

fn py2v_round_int1(x i64, digits int) int {
	if digits >= 0 {
		return int(x)
	}
	if digits < -18 {
		if digits == -19 && (x > 5000000000000000000 || x < -5000000000000000000) {
			py2v_integer_overflow1('round', 'rounding')
		}
		return 0
	}
	mut unit := i64(1)
	for step := digits; step < 0; step++ {
		unit *= 10
	}
	mut quotient := x / unit
	twice := 2 * math.abs(x - quotient * unit)
	if twice > unit || (twice == unit && quotient % 2 != 0) {
		quotient += if x < 0 { -1 } else { 1 }
	}
	return py2v_integer_mul1(int(quotient), int(unit), 'round', 'rounding')
}

fn py2v_tuple_text1[T](values []T) string {
	mut items := []pyrt.Value{cap: values.len}
	for value in values {
		items << pyrt.box(value)
	}
	return pyrt.str(pyrt.tuple_of(...items))
}

fn main() {
	x := 2.675
	a := 2.5
	b := 0.125
	n := 1234
	println('${py2v_float_text1(py2v_round_float1(x, 2))} ${int(math.round_to_even(f64(a)))} ${py2v_float_text1(py2v_round_float1(b, 1))}')
	println((py2v_integer_sum1([int(math.round_to_even(f64(x))), 1], 0, 'print_fidelity_inline_results.py:20')).str() + ' ' + (arrays.max([
		int(math.round_to_even(f64(x))),
		2,
	]) or { panic('!') }).str() + ' ' + (py2v_float_text1(arrays.min([
		py2v_round_float1(a, 0),
		1.5,
	]) or { panic('!') })).str())
	println('${py2v_float_text1(py2v_round_float1(py2v_round_float1(x, 2), 1))} ${py2v_float_text1(py2v_round_float1(x, 2) * 2)} ${py2v_float_text1(2 * py2v_round_float1(x, 2))} ${py2v_float_text1(py2v_round_float1(x, 2) + py2v_round_float1(b, 2))}')
	println((py2v_integer_mul1(py2v_round_int1(n, -2), 2, 'print_fidelity_inline_results.py:22', 'multiplication')).str() + ' ' + (py2v_round_int1(n, -2) + py2v_round_int1(n, 1)).str() + ' ' + ((py2v_round_int1(n, -1)).str() + '!').str())
	println('${py2v_float_text1(py2v_round_float1(x, 2) * 2 + 1)} ${py2v_float_text1(-py2v_round_float1(x, 2))} ${py2v_float_text1(math.abs(py2v_round_float1(-x, 2)))} ${py2v_float_text1(py2v_round_float1(x, 2) / f64(2))}')
	println(([0.25, 0.35].map(py2v_round_float1(it, 1))).str() + ' ' + ([0.5, 1.5].map(py2v_integer_mul1(int(math.round_to_even(f64(it))), 2, 'print_fidelity_inline_results.py:24', 'multiplication'))).str())
	println(('${py2v_float_text1(py2v_round_float1(x, 2) * 2)} ${py2v_integer_mul1(int(math.round_to_even(f64(a))), 3, 'print_fidelity_inline_results.py:25', 'multiplication')}').str() + ' ' + (py2v_integer_mul1(part(2.5), 2, 'print_fidelity_inline_results.py:25', 'multiplication')).str() + ' ' + (py2v_float_text1(part(3.5) + 0.5)).str())
	t := rows(2)
	println(('t=' + py2v_tuple_text1(t)).str() + ' ' + (py2v_tuple_text1(t).len_utf8()).str() + ' ' + (py2v_tuple_text1(t).repeat(2)).str() + ' ' + ('${py2v_tuple_text1(t)}${py2v_tuple_text1(t)}').str())
	println('${py2v_tuple_text1(rows(1)) + py2v_tuple_text1(rows(1))} ${[py2v_tuple_text1(rows(1))]}')
}
