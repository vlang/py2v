module main

import strconv
import arrays

fn squares(n int) []int {
	return py2v_range_array1(0, py2v_range_bound1(n), 1).map(py2v_integer_mul1(it, it, 'small_syntax_starred_print.py:2', 'multiplication'))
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
	nums := [int(3), 1, 2]
	empty := []int{}
	flags := [bool(true), false]
	ratios := [f64(0.5), 2.0, 1e+16]
	words := ["it's", 'ok']
	println(py2v_items_text1(nums).join(','))
	println(py2v_items_text1(squares(4)).join(', '))
	println(py2v_items_text1(nums).join(' '))
	println(arrays.flatten([[('Sorted order is:').str()], py2v_items_text1(nums)]).join(' '))
	println(arrays.flatten([py2v_items_text1(empty), [('after empty').str()]]).join(' '))
	println(arrays.flatten([[('a').str()], py2v_items_text1(empty), [('b').str()]]).join('|'))
	println(arrays.flatten([py2v_items_text1(flags), py2v_items_text1(ratios)]).join(' '))
	print(py2v_items_text1(words).join('-') + '!\n')
	print(py2v_items_text1(nums).join(' '))
	println('')
}
