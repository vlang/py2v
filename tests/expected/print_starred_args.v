module main

import strconv
import arrays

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

fn py2v_items_text1[T](values T) []string {
	mut items := []string{}
	$if T is []bool {
		for value in values {
			items << if value { 'True' } else { 'False' }
		}
	} $else $if T is string {
		for value in values.runes() {
			items << value.str()
		}
	} $else $if T is []f64 || T is []f32 {
		for value in values {
			items << py2v_float_text1(value)
		}
	} $else $if T is []int || T is []i64 || T is []u64 || T is []u8 || T is []rune || T is []string {
		for value in values {
			items << value.str()
		}
	} $else {
		$compile_error('py2v_unsupported_starred_print: print(*values) needs a list of bool, number or str')
	}
	return items
}

fn main() {
	xs := [int(1), 2, 3]
	empty := []int{}
	println(arrays.flatten([py2v_items_text1(xs), [(0).str()]]).join(' '))
	println(arrays.flatten([[('start').str()], py2v_items_text1(xs), [('end').str()]]).join(' '))
	println(arrays.flatten([py2v_items_text1(empty), [(0).str()]]).join(' '))
	println(arrays.flatten([py2v_items_text1(xs), py2v_items_text1(empty)]).join(' '))
}
