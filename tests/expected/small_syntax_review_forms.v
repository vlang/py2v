module main

import pyrt
import strconv
import arrays

fn py2v_truth1[T](value T) bool {
	$if T is bool {
		return value
	} $else $if T is rune {
		return true
	} $else $if T is $int || T is $float {
		return value != 0
	} $else $if T is string || T is $array || T is $map {
		return value.len > 0
	} $else {
		$compile_error('py2v_unsupported_truth_value: all() and any() need bool, number, str, list or dict elements')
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
	xs := [0, 1]
	println(pyrt.str(pyrt.box([xs.any(py2v_truth1(it)), xs.all(py2v_truth1(it))])))
	println(pyrt.str(pyrt.box({
		'a': xs.any(py2v_truth1(it))
		'b': xs.all(py2v_truth1(it))
	})))
	println(arrays.flatten([[]string{}, [(7).str()]]).join(' '))
	println(py2v_items_text1('hi').join(' '))
	println((if true { 'True' } else { 'False' }).str() + ' ' + (if false {
		'True'
	} else {
		'False'
	}).str())
}
