module main

import math
import math.big as py2v_big

pub struct Plain {
pub mut:
	n int
}

fn (mut self Plain) init(n int) {
	self.n = n
}

fn (self Plain) py2v_dunder_repr() string {
	return 'Plain(${self.n})'
}

fn (self Plain) str() string {
	return self.py2v_dunder_repr()
}

pub fn py2v_new_plain(n int) Plain {
	mut py2v_instance := Plain{}
	py2v_instance.init(n)
	return py2v_instance
}

pub struct Base {
pub mut:
	n int
}

fn (mut self Base) init(n int) {
	self.n = n
}

fn (self Base) py2v_dunder_repr() string {
	return 'Base(${self.n})'
}

fn (self Base) str() string {
	return self.py2v_dunder_repr()
}

pub fn py2v_new_base(n int) Base {
	mut py2v_instance := Base{}
	py2v_instance.init(n)
	return py2v_instance
}

pub struct Child {
	Base
}

fn (self Child) py2v_dunder_repr() string {
	return 'Child(${self.n})'
}

fn (self Child) str() string {
	return self.py2v_dunder_repr()
}

pub struct Money {
pub mut:
	cents int
}

fn (self Money) py2v_dunder_repr() string {
	return '$${math.divide_floored[int](self.cents, 100).quot}.${py2v_format1(math.modulo_floored[int](self.cents, 100), '', '', '', true, 2, '', -1, 'd')}'
}

fn (self Money) str() string {
	return self.py2v_dunder_repr()
}

pub struct Pair {
pub mut:
	a int
	b int
}

fn (self Pair) py2v_dunder_repr() string {
	return '<${self.a}|${self.b}>'
}

fn (self Pair) str() string {
	return self.py2v_dunder_repr()
}

pub struct Both {
pub mut:
	n int
}

fn (mut self Both) init(n int) {
	self.n = n
}

fn (self Both) py2v_dunder_repr() string {
	return 'Both(${self.n})'
}

fn (self Both) str() string {
	return 'both ${self.n}'
}

pub fn py2v_new_both(n int) Both {
	mut py2v_instance := Both{}
	py2v_instance.init(n)
	return py2v_instance
}

fn describe(p Plain) string {
	return p.str() + '/' + '${p}' + '/' + '${p}'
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

fn main() {
	p := py2v_new_plain(3)
	println(p)
	println([p, py2v_new_plain(4)])
	println(describe(p))
	println('p is ${p} and ${[p]}')
	println((py2v_new_base(1)).str() + ' ' + (Child{
		Base: Base{ n: 2 }
	}).str() + ' ' + ([py2v_new_base(3)]).str() + ' ' + ([Child{
		Base: Base{ n: 4 }
	}]).str())
	println((Money{
		cents: 1234
	}).str() + ' ' + ([Money{
		cents: 5
	}]).str())
	println((Pair{
		a: 1
		b: 2
	}).str() + ' ' + ([Pair{
		a: 3
		b: 4
	}]).str())
	println('${py2v_new_both(1)} ${(py2v_new_both(2)).str()}')
	for q in [py2v_new_plain(1), py2v_new_plain(2)] {
		print(q.str() + ' ')
	}
	println('')
}
