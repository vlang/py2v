module main

import math
import strconv

fn molarity_to_normality(nfactor int, moles f64, volume f64) int {
	return int(math.round_to_even(f64(f64(py2v_true_div1(moles, volume)) * nfactor)))
}

fn moles_to_pressure(volume f64, moles f64, temperature f64) int {
	return int(math.round_to_even(f64(f64(py2v_true_div1(moles * 0.0821 * temperature, volume)))))
}

fn nearest(x f64) int {
	return int(math.round_to_even(f64(x)))
}

fn as_int(x f64) int {
	return int(math.round_to_even(f64(x)))
}

fn plain(x f64) int {
	return int(math.round_to_even(f64(x)))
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

fn main() {
	println(molarity_to_normality(2, 3.1, 0.31))
	println(molarity_to_normality(4, 11.4, 5.7))
	println('${moles_to_pressure(0.82, 3, 300)} ${moles_to_pressure(8.2, 5, 200)}')
	println('${nearest(2.5)} ${nearest(3.5)} ${nearest(-2.5)} ${nearest(-0.5)}')
	println('${as_int(4.5)} ${as_int(-4.5)} ${plain(5.5)} ${plain(-5.5)}')
	value := nearest(6.5)
	println(value.str() + ' ' + (py2v_integer_mul1(value, 2, 'print_fidelity_round_float_return.py:32', 'multiplication')).str() + ' ' + (py2v_float_text1(f64(value) / 4)).str())
	println('${nearest(7.5)} ${(nearest(8.5)).str()}')
	println('${2} ${-4} ${1}')
}
