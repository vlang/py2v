module main

import math

const morse = {
	'A': '.-'
	'B': '-...'
	'C': '-.-.'
}

const reverse = (fn (py2v_comp_map1 map[string]string) map[string]string {
	mut py2v_comp_result2 := map[string]string{}
	for py2v_comp_key3, py2v_comp_value4 in py2v_comp_map1 {
		py2v_comp_entry_key5 := py2v_comp_value4
		py2v_comp_entry_value6 := py2v_comp_key3
		py2v_comp_result2[py2v_comp_entry_key5] = py2v_comp_entry_value6
	}
	return py2v_comp_result2
})(morse)

const letters = morse.keys().map(it)

const squares = []int{len: 5, init: index}.map(py2v_integer_mul1(it, it, 'module_constant_comprehensions.py:7', 'multiplication'))

const evens = []int{len: 10, init: index}.filter(math.modulo_floored[int](it, 2) == 0 && it > 2).map(it)

const powers = (fn () map[string]i64 {
	mut result := map[string]i64{}
	for digit in []int{len: 10, init: index} {
		result[digit.str()] = py2v_integer_power1(digit, 5, 'module_constant_comprehensions.py:10')
	}
	return result
}())

const alphabet = 'abcde'

const vowels = alphabet.split('').filter('aeiou'.contains(it)).map(it)

const signs = py2v_range_array1(py2v_range_bound1(-2), py2v_range_bound1(2), 1).map((-it).str())

const limit = squares.len + evens.len

fn decode(code string) string {
	return reverse[code]
}

fn digit_power_sum(number int) int {
	return py2v_integer_inferred_sum1(number.str().split('').map(powers[it]), 0, 'module_constant_comprehensions.py:24')
}

fn describe() string {
	return letters.join(' ') + ' ' + vowels.join(' ') + ' ' + signs.join(' ')
}

fn square(index int) int {
	return squares[index] + limit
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

fn py2v_integer_power1(a int, b int, site string) int {
	if b < 0 { panic('py2v_unsupported_integer_power: a negative exponent needs a float result') }
	mut base, mut exponent := a, b
	mut result := 1
	for exponent != 0 {
		if exponent & 1 != 0 {
			result = py2v_integer_mul1(result, base, site, 'power')
		}
		exponent >>= 1
		if exponent != 0 {
			base = py2v_integer_mul1(base, base, site, 'power')
		}
	}
	return result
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

fn py2v_integer_inferred_sum1[T](items []T, start int, site string) T {
	$if T is u64 {
		$compile_error('py2v_unsupported_wide_integer: sum may exceed u64')
	} $else $if T is $int {
		value := py2v_integer_sum1(items, start, site)
		if value < int(math.minof[T]()) || value > int(math.maxof[T]()) {
			py2v_integer_overflow1(site, 'integer narrowing')
		}
		return T(value)
	} $else $if T is $float {
		$compile_error('py2v_unsupported_unproven_float_sum: Python element types are not proven')
	} $else {
		$compile_error('py2v_unsupported_integer_sum: expected native integer elements')
	}
}

fn main() {
	lengths := (fn (py2v_comp_map7 map[string]string) map[string]int {
		mut py2v_comp_result8 := map[string]int{}
		for py2v_comp_key9, py2v_comp_value10 in py2v_comp_map7 {
			if !(py2v_comp_key9 != 'B') { continue }
			py2v_comp_entry_key11 := py2v_comp_key9
			py2v_comp_entry_value12 := py2v_comp_value10.len_utf8()
			py2v_comp_result8[py2v_comp_entry_key11] = py2v_comp_entry_value12
		}
		return py2v_comp_result8
	})(morse)
	countdown := py2v_range_array1(py2v_range_bound1(5), py2v_range_bound1(0), py2v_range_bound1(-1)).map(it)
	triangles := []int{len: 8 - 1, init: index + 1}.map(int(0.5 * it * (it + 1)))
	println((decode('.-')).str() + ' ' + (decode('-.-.')).str() + ' ' + (lengths.len).str())
	println('${digit_power_sum(4150)} ${triangles} ${countdown}')
	println('${describe()} ${evens}')
	println(square(3))
	println('${lengths} ${squares}')
}
