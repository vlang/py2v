module main

import strconv

fn is_prime(n int) bool {
	return n > 1 && py2v_range_array1(py2v_range_bound1(2), py2v_range_bound1(n), 1).map(py2v_integer_mod1(n, it, 'module_constant_comprehension_refusals.py:9')).all(py2v_truth1(it))
}

fn show() {
	println('${primes} ${inverses} ${stepped} ${growing} ${from_set} ${grid} ${pairs} ${tracked} ${late}')
	println((py2v_container_text1(checks)).str() + ' ' + labels.str() + ' ' + fallbacks.str() + ' ' + names.str() + ' ' + (if same {
		'True'
	} else {
		'False'
	}).str() + ' ' + chosen.str() + ' ' + wholes.str())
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

@[inline]
fn py2v_integer_mod1(a int, b int, _ string) int {
	if b == 0 { panic('ZeroDivisionError: integer modulo by zero') }
	if b == -1 { return 0 }
	r := a % b
	adjust := r != 0 && (r < 0) != (b < 0)
	return if adjust { r + b } else { r }
}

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

fn py2v_true_div1(a f64, b f64) f64 {
	if b == 0 {
		panic('division by zero')
	}
	return a / b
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

type Py2vNumber = f64 | int

fn (value Py2vNumber) str() string {
	return match value {
		f64 { py2v_float_text1(value) }
		int { value.str() }
	}
}

fn py2v_container_text1[T](value T) string {
	$if T is bool {
		return if value { 'True' } else { 'False' }
	} $else $if T is int || T is i64 || T is u64 {
		return value.str()
	} $else $if T is string {
		return py2v_quoted_text1(value)
	} $else $if T is $array {
		mut items := []string{cap: value.len}
		for item in value {
			items << py2v_container_text1(item)
		}
		return '[' + items.join(', ') + ']'
	} $else $if T is $map {
		mut items := []string{cap: value.len}
		for key, item in value {
			items << py2v_container_text1(key) + ': ' + py2v_container_text1(item)
		}
		return '{' + items.join(', ') + '}'
	} $else {
		$compile_error('py2v_unsupported_container_text: Python text of a list or dict needs bool, int or str items')
	}
}

fn main() {
	step := 0
	mut numbers := [3, 1, 2]
	digits := [1, 2, 3]
	primes := []int{len: 10, init: index}.filter(is_prime(it)).map(it)
	inverses := []int{len: 4 - 1, init: index + 1}.map(py2v_true_div1(1, it))
	stepped := py2v_range_array1(py2v_range_bound1(0), py2v_range_bound1(10), py2v_range_bound1(step + 2)).map(it)
	growing := numbers.map(it)
	from_set := py2v_unsupported_set_iteration('native set iteration cannot preserve CPython order').map(py2v_integer_mul1(it, 2, 'module_constant_comprehension_refusals.py:19', 'multiplication'))
	grid := []int{len: 2, init: index}.map([0].repeat(2))
	pairs := []int{len: 2, init: index}.map(it + b)
	mut tracked := []int{len: 3, init: index}.map(py2v_integer_mul1(it, 2, 'module_constant_comprehension_refusals.py:22', 'multiplication'))
	checks := []int{len: 3, init: index}.map(it > 1)
	labels := []int{len: 3, init: index}.map(if it > 1 { 'big' } else { 'small' })
	fallbacks := []int{len: 3, init: index}.map(if it != 0 { it } else { 9 })
	marks := {
		"'": 1
		'a': 2
	}
	names := marks.keys().map(it)
	same := [step, 1] == [step, 1]
	chosen := if step != 0 { Py2vNumber(int(step)) } else { Py2vNumber(f64(1.5)) }
	wholes := []int{len: 3, init: index}.map(int(f64(it) / 2))
	println('start')
	late := []int{len: 3, init: index}.map(it + 1)
	numbers << 4
	tracked << 7
	show()
}
