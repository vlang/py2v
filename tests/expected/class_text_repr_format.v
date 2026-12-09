module main

import math
import math.big as py2v_big
import strconv

pub struct Money {
pub mut:
	cents int
	rate  f64
	name  string
	ok    bool
}

fn (mut self Money) init(cents int, rate f64, name string, ok bool) {
	self.cents = cents
	self.rate = rate
	self.name = name
	self.ok = ok
}

fn (self Money) py2v_dunder_repr() string {
	return '$${math.divide_floored[int](self.cents, 100).quot}.${py2v_format1(math.modulo_floored[int](self.cents, 100), '', '', '', true, 2, '', -1, 'd')} ${py2v_format1(self.rate, '', '', '', false, 0, '', 3, 'f')} [${py2v_format1(self.name, '', '>', '', false, 6, '', -1, '')}] ${py2v_format1(self.cents, '', '', '', false, 0, ',', -1, '')} ${py2v_format1(self.rate, '', '', '', false, 8, '', 2, 'e')} ${self.cents} ${py2v_format_radix1(self.cents, '', '', '', false, 0, '', -1, 'x')} ${self.cents} ${py2v_float_text1(self.rate)} ${py2v_bool_text1(self.ok)} ${self.cents} ${self.name}'
}

fn (self Money) str() string {
	return self.py2v_dunder_repr()
}

pub fn py2v_new_money(cents int, rate f64, name string, ok bool) Money {
	mut py2v_instance := Money{}
	py2v_instance.init(cents, rate, name, ok)
	return py2v_instance
}

pub struct Count {
pub mut:
	n int
}

fn (mut self Count) init(n int) {
	self.n = n
}

fn (self Count) py2v_dunder_repr() string {
	return 'Count(${self.n}, ${self.n}, ${'ab':5}|)'
}

fn (self Count) str() string {
	return self.py2v_dunder_repr()
}

pub fn py2v_new_count(n int) Count {
	mut py2v_instance := Count{}
	py2v_instance.init(n)
	return py2v_instance
}

pub struct Tally {
	Count
}

fn (self Tally) str() string {
	return self.py2v_dunder_repr()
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

fn py2v_format_radix1[T](value T, fill string, align string, sign string, zero bool, width int, group string, _ int, typ string) string {
	kind := typ[typ.len - 1]
	base := match kind {
		`b` { 2 }
		`o` { 8 }
		else { 16 }
	}
	mut negative := false
	mut magnitude := u64(0)
	$if T is u64 {
		magnitude = value
	} $else {
		x := i64(value)
		negative = x < 0
		magnitude = if negative { u64(-(x + 1)) + 1 } else { u64(x) }
	}
	mut prefix := if negative {
		'-'
	} else if sign == '-' {
		''
	} else {
		sign
	}
	if typ.len == 2 {
		prefix += '0' + kind.ascii_str()
	}
	mut digits := strconv.format_uint(magnitude, base)
	if kind == `X` {
		digits = digits.to_upper()
	}
	a := if align != '' {
		align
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
	if group == '_' {
		if a == '=' && f == '0' {
			mut length := digits.len
			for prefix.len + length + (length - 1) / 4 < width { length++ }
			digits = '0'.repeat(length - digits.len) + digits
		}
		mut parts := []string{}
		mut begin := (digits.len - 1) % 4 + 1
		parts << digits[..begin]
		for begin < digits.len {
			parts << digits[begin..begin + 4]
			begin += 4
		}
		digits = parts.join('_')
	}
	pad := width - prefix.len - digits.len
	if pad <= 0 {
		return prefix + digits
	}
	return match a {
		'<' { prefix + digits + f.repeat(pad) }
		'^' { f.repeat(pad / 2) + prefix + digits + f.repeat(pad - pad / 2) }
		'=' { prefix + f.repeat(pad) + digits }
		else { f.repeat(pad) + prefix + digits }
	}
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

fn py2v_bool_text1(value bool) string {
	return if value { 'True' } else { 'False' }
}

fn main() {
	println(py2v_new_money(1234, 0.5, 'ab', true))
	println([py2v_new_money(5, 1.25, 'xyz', false)])
	println('${py2v_new_count(3)} ${[py2v_new_count(-4)]}')
	println(Tally{
		Count: Count{ n: 7 }
	})
}
