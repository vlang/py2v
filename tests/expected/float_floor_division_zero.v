module main

import math
import strconv
import math.big as py2v_big

fn floored(a f64, b f64) f64 {
	return py2v_float_floor_div1(a, b)
}

fn mixed(n int, b f64) f64 {
	return py2v_float_floor_div1(n, b)
}

fn scaled(a f64, n int) f64 {
	return py2v_float_floor_div1(a, n)
}

fn remainder(a f64, b f64) f64 {
	return py2v_float_mod1(f64(a), f64(b))
}

fn guarded(a f64, b f64) f64 {
	return if b != 0 { math.floor(a / b) } else { 0.0 }
}

fn buckets(values []f64, width f64) []f64 {
	return values.map(py2v_float_floor_div1(it, width))
}

fn label(a f64, b f64) string {
	return '${py2v_float_text1(py2v_float_floor_div1(a, b))} ${py2v_format1(py2v_float_mod1(f64(a), f64(b)), '', '', '', false, 0, '', 2, 'f')}'
}

fn steps(total f64, width f64) f64 {
	return py2v_float_floor_div1(total, width)
}

fn shrink(mut levels []f64, d f64) []f64 {
	levels[1] = py2v_float_floor_div1(levels[1], d)
	mut x := levels[0]
	x = py2v_float_floor_div1(x, d)
	x = math.floor(x / 2.0)
	return [x, levels[1]]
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

fn py2v_float_floor_div1(a f64, b f64) f64 {
	if b == 0 {
		panic('ZeroDivisionError: division by zero')
	}
	remainder := math.fmod(a, b)
	mut quotient := (a - remainder) / b
	if remainder != 0 && (remainder < 0) != (b < 0) { quotient-- }
	if quotient == 0 { return math.copysign(0.0, a / b) }
	floored := math.floor(quotient)
	return if quotient - floored > 0.5 { floored + 1.0 } else { floored }
}

fn py2v_float_mod1(a f64, b f64) f64 {
	if b == 0 { panic('float modulo by zero') }
	mut r := math.fmod(a, b)
	if r != 0 {
		if (r < 0) != (b < 0) { r += b }
	} else {
		r = math.copysign(0.0, b)
	}
	return r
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

fn main() {
	println('${py2v_float_text1(floored(7.0, 2.0))} ${py2v_float_text1(floored(-7.0, 2.0))} ${py2v_float_text1(floored(7.0, -2.0))} ${py2v_float_text1(floored(1.0, 0.1))} ${py2v_float_text1(floored(0.3, 0.1))}')
	println((py2v_float_text1(floored(-0.0, 3.0))).str() + ' ' + (py2v_float_text1(floored(0.0, -3.0))).str() + ' ' + (py2v_float_text1(floored(5.0, 'inf'.f64()))).str() + ' ' + (py2v_float_text1(floored(-5.0, 'inf'.f64()))).str())
	println((py2v_float_text1(floored('inf'.f64(), 3.0))).str() + ' ' + (py2v_float_text1(floored('nan'.f64(), 2.0))).str() + ' ' + (py2v_float_text1(floored(-1e-308, 1e+308))).str())
	println('${py2v_float_text1(mixed(7, 2.0))} ${py2v_float_text1(scaled(7.5, 2))} ${py2v_float_text1(scaled(-7.5, 2))} ${py2v_float_text1(remainder(-7.5, 2.0))} ${py2v_float_text1(remainder(7.5, -2.0))}')
	println('${py2v_float_text1(guarded(1.0, 0.0))} ${py2v_float_text1(guarded(9.0, 4.0))} ${buckets([
		0.5,
		1.5,
		-0.5,
	], 1.0)} ${label(7.0, 2.0)}')
	println((py2v_float_text1(steps(1.0, 0.25))).str() + ' ' + (py2v_float_text1(steps(1.0, 0.3))).str() + ' ' + (if floored(7.0, 2.0) == 3.0 {
		'True'
	} else {
		'False'
	}).str() + ' ' + ([floored(9.0, 2.0)]).str() + ' ' + ({
		'q': floored(9.0, 2.0)
	}).str())
	println(shrink(mut [9.0, 9.0], 2.0))
}
