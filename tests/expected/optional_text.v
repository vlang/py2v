module main

import pyrt
import math
import strconv

pub struct Point {
pub mut:
	x int
	y int
}

fn (mut self Point) init(x int, y int) {
	self.x = x
	self.y = y
}

fn (self Point) str() string {
	return '(${self.x}, ${self.y})'
}

fn (self Point) py2v_dunder_repr() string {
	return 'Point(${self.x}, ${self.y})'
}

pub fn py2v_new_point(x int, y int) Point {
	mut py2v_instance := Point{}
	py2v_instance.init(x, y)
	return py2v_instance
}

pub struct Tag {
pub mut:
	name string
}

fn (mut self Tag) init(name string) {
	self.name = name
}

fn (self Tag) py2v_dunder_repr() string {
	return 'Tag ' + self.name
}

fn (self Tag) str() string {
	return self.py2v_dunder_repr()
}

pub fn py2v_new_tag(name string) Tag {
	mut py2v_instance := Tag{}
	py2v_instance.init(name)
	return py2v_instance
}

pub struct Shelf {
pub mut:
	count ?int
	label ?string
	ratio ?f64
}

fn (mut self Shelf) init(count ?int, label ?string) {
	self.count = count
	self.label = label
	self.ratio = none
}

fn (self Shelf) first() ?int {
	return self.count
}

// @staticmethod
fn Shelf.parse(text string) ?int {
	return if pyrt.to_bool(pyrt.invoke(pyrt.box(text), 'isdigit')) {
		(py2v_int_base1(text, 10, 'optional_text.py:35') or { panic('ValueError: ' + err.msg()) })
	} else {
		none
	}
}

pub fn py2v_new_shelf(count ?int, label ?string) Shelf {
	mut py2v_instance := Shelf{}
	py2v_instance.init(count, label)
	return py2v_instance
}

pub struct Drawer {
	Shelf
}

pub fn py2v_new_drawer(count ?int, label ?string) Drawer {
	mut py2v_instance := Drawer{}
	py2v_instance.init(count, label)
	return py2v_instance
}

fn half(n int) ?int {
	if math.modulo_floored[int](n, 2) == 0 {
		return math.divide_floored[int](n, 2).quot
	}
	return none
}

fn find(points []Point, x int) ?Point {
	for p in points {
		if p.x == x {
			return p
		}
	}
	return none
}

fn tagged(name string) ?Tag {
	return if name != '' { py2v_new_tag(name) } else { none }
}

fn show(value ?int, name ?string, flag ?bool) {
	println('${py2v_optional_text1(value)} ${py2v_optional_text1(name)} ${py2v_optional_text1(flag)}')
	println(py2v_optional_text1(value) + '|' + py2v_optional_text1(name))
	println('${py2v_optional_repr1(value)} ${py2v_optional_repr1(name)} ${py2v_optional_repr1(flag)}')
	println('${py2v_optional_text1(value)} ${py2v_optional_repr1(name)} ${py2v_optional_text1(flag)}')
	println('${py2v_optional_text1(value)} and ${py2v_optional_text1(name)}')
	println(('${py2v_optional_repr1(name)}, ${py2v_optional_text1(flag)}, ${py2v_optional_repr1(value)}').str() + ' ' + ('${py2v_optional_repr1(name)}').str())
	println('${py2v_optional_text1(value)} or ${py2v_optional_text1(name)}')
	println((py2v_optional_text1([value, value])).str() + ' ' + ('(' + [
		py2v_optional_repr1(name),
		py2v_optional_repr1(flag),
	].join(', ') + ')').str() + ' ' + (py2v_optional_text1({
		'k': value
	})).str())
}

fn main_func() {
	show(3, "it's", true)
	show(none, none, none)
	println('${py2v_optional_text1(half(8))} ${py2v_optional_text1(half(7))}')
	println('${py2v_optional_text1(half(8))} ${py2v_optional_text1(half(7))}')
	mut ratio := ?f64(none)
	println('${py2v_optional_text1(ratio)} ${py2v_optional_text1([ratio])} ${py2v_optional_text1(ratio)}')
	ratio = 2.0
	println('${py2v_optional_text1(ratio)} ${py2v_optional_text1([ratio])} ${py2v_optional_text1(ratio)}')
	points := [py2v_new_point(1, 2), py2v_new_point(3, 4)]
	println('${py2v_optional_text1(find(points, 3))} ${py2v_optional_text1(find(points, 5))}')
	println(py2v_optional_text1([find(points, 1), find(points, 5)]))
	println('${py2v_optional_repr1(find(points, 1))} ${py2v_optional_text1(find(points, 1))}')
	println((py2v_optional_text1(tagged('a'))).str() + ' ' + (py2v_optional_text1(tagged(''))).str() + ' ' + (py2v_optional_text1([tagged('b')])).str())
	mut shelf := py2v_new_shelf(4, none)
	println('${py2v_optional_text1(shelf.count)} ${py2v_optional_text1(shelf.label)} ${py2v_optional_text1(shelf.ratio)} ${py2v_optional_text1(shelf.first())}')
	println(('${py2v_optional_text1(shelf.count)} ${py2v_optional_repr1(shelf.label)}').str() + ' ' + (py2v_optional_text1([
		shelf.count,
		shelf.first(),
	])).str())
	shelf.count = none
	shelf.label = 'top'
	shelf.ratio = 0.5
	println('${py2v_optional_text1(shelf.count)} ${py2v_optional_text1(shelf.label)} ${py2v_optional_text1(shelf.ratio)} ${py2v_optional_text1(shelf.first())}')
	println(('${py2v_optional_text1(shelf.count)} ${py2v_optional_repr1(shelf.label)}').str() + ' ' + (py2v_optional_text1([shelf.label])).str() + ' ' + (py2v_optional_text1({
		'r': shelf.ratio
	})).str())
	drawer := py2v_new_drawer(none, 'low')
	println((py2v_optional_text1(drawer.first())).str() + ' ' + (py2v_optional_text1(drawer.label)).str() + ' ' + (py2v_optional_text1(Shelf.parse('12'))).str() + ' ' + (py2v_optional_text1(Shelf.parse('x'))).str())
	flag := true
	point := py2v_new_point(5, 6)
	tag := py2v_new_tag('c')
	println((py2v_optional_text1(flag)).str() + ' ' + (py2v_optional_text1(flag)).str() + ' ' + (py2v_optional_text1(point)).str() + ' ' + (py2v_optional_text1(point)).str() + ' ' + ('${py2v_optional_text1(tag)}').str() + ' ' + (py2v_optional_text1([tag])).str() + ' ' + ('${py2v_optional_text1(flag)} ${py2v_optional_repr1(point)}').str() + ' ' + ('(' + [
		py2v_optional_repr1(flag),
		py2v_optional_repr1(2.5),
	].join(', ') + ')').str())
	halves := []int{len: 4, init: index}.map(half(it))
	for h in halves {
		print((py2v_optional_text1(h)).str() + ' ')
	}
	println('')
	for i, h in halves {
		print(('${i}:${py2v_optional_text1(h)}').str() + ' ')
	}
	println('')
	println('${halves.map(py2v_optional_text1(it))} ${py2v_optional_text1(halves[1])} ${py2v_optional_text1(halves[2])}')
	mut sizes := map[string]?int{}
	sizes['a'] = 1
	sizes['b'] = none
	for key, size in sizes {
		println('${key} ${py2v_optional_text1(size)}')
	}
	println('${py2v_optional_text1(sizes)} ${py2v_optional_text1(later(1))} ${py2v_optional_text1(later(0))}')
	found := half(5)
	if found != none {
		println('even ${py2v_optional_text1(found)}')
	} else {
		println('odd ${py2v_optional_text1(found)}')
	}
	println((py2v_optional_text1(later(1))).str() + ' ' + (py2v_optional_text1(later(0))).str() + ' ' + ('(' + [
		py2v_optional_repr1(later(1)),
		py2v_optional_repr1(2.5),
	].join(', ') + ')').str() + ' ' + (py2v_optional_text1({
		'k': half(2)
	})).str())
	println(('${py2v_optional_text1(half(8))} and ${py2v_optional_repr1(later(1))}, ${py2v_optional_percent_int_text1(half(4))}').str() + ' ' + ('${py2v_optional_repr1(later(0))}').str() + ' ' + ('${py2v_optional_text1(half(3))}').str())
	println(('${py2v_optional_text1(half(7))} or ${py2v_optional_text1(later(1))}').str() + ' ' + ('${py2v_optional_text1(shelf.label)}').str())
}

fn later(n int) ?string {
	return if n != 0 { 'set' } else { none }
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

fn py2v_optional_text1[T](value T) string {
	$if T is $option {
		return if v := value { py2v_optional_text1(v) } else { 'None' }
	} $else $if T is $pointer {
		return py2v_optional_text1(*value)
	} $else $if T is $array {
		mut items := []string{cap: value.len}
		for item in value {
			items << py2v_optional_repr1(item)
		}
		return '[' + items.join(', ') + ']'
	} $else $if T is $map {
		mut items := []string{cap: value.len}
		for key, item in value {
			items << py2v_optional_repr1(key) + ': ' + py2v_optional_repr1(item)
		}
		return '{' + items.join(', ') + '}'
	} $else $if T is bool {
		return if value { 'True' } else { 'False' }
	} $else $if T is $float {
		return py2v_float_text1(value)
	} $else $if T is string {
		return value
	} $else {
		$for method in T.methods {
			$if method.name == 'str' {
				return value.str()
			}
		}
		$for method in T.methods {
			$if method.name == 'py2v_dunder_repr' {
				return value.py2v_dunder_repr()
			}
		}
		$if T is $struct {
			flush_stdout()
			eprintln('py2v unsupported: default Python object representation requires runtime identity')
			exit(1)
		}
		return value.str()
	}
}

fn py2v_optional_repr1[T](value T) string {
	$if T is $option {
		return if v := value { py2v_optional_repr1(v) } else { 'None' }
	} $else $if T is $pointer {
		return py2v_optional_repr1(*value)
	} $else $if T is $array {
		mut items := []string{cap: value.len}
		for item in value {
			items << py2v_optional_repr1(item)
		}
		return '[' + items.join(', ') + ']'
	} $else $if T is $map {
		mut items := []string{cap: value.len}
		for key, item in value {
			items << py2v_optional_repr1(key) + ': ' + py2v_optional_repr1(item)
		}
		return '{' + items.join(', ') + '}'
	} $else $if T is bool {
		return if value { 'True' } else { 'False' }
	} $else $if T is $float {
		return py2v_float_text1(value)
	} $else $if T is string {
		return py2v_quoted_text1(value)
	} $else {
		$for method in T.methods {
			$if method.name == 'py2v_dunder_repr' {
				return value.py2v_dunder_repr()
			}
		}
		$if T is $struct {
			flush_stdout()
			eprintln('py2v unsupported: default Python object representation requires runtime identity')
			exit(1)
		}
		return value.str()
	}
}

fn py2v_quoted_text1(value string) string {
	return pyrt.repr(value)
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

fn py2v_optional_percent_int_text1[T](value T) string {
	$if T is $option {
		if v := value { return v.str() }
		flush_stdout()
		eprintln('py2v unsupported: %d on None requires TypeError')
		exit(1)
	} $else {
		return value.str()
	}
}

fn main() {
	main_func()
}
