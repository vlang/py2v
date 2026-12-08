module main

import strconv
import pyrt

type Any = pyrt.Value

fn (a Any) + (b Any) Any {
	return pyrt.add(a, b) or { panic(err) }
}

fn (a Any) - (b Any) Any {
	return pyrt.sub(a, b) or { panic(err) }
}

fn (a Any) * (b Any) Any {
	return pyrt.mul(a, b) or { panic(err) }
}

fn (a Any) / (b Any) Any {
	return pyrt.truediv(a, b) or { panic(err) }
}

fn (a Any) % (b Any) Any {
	return pyrt.mod(a, b) or { panic(err) }
}

fn (a Any) < (b Any) bool {
	return pyrt.lt(a, b) or { panic(err) }
}

fn harmonic_mean(values []Any) f64 {
	mut answer := pyrt.box(0)
	for val in values {
		answer = pyrt.plus(answer, pyrt.over(pyrt.box(1), val))
	}
	return pyrt.to_float(pyrt.over(pyrt.box(values.len), answer))
}

fn product(values []Any) Any {
	mut answer := pyrt.box(1)
	for value in values {
		answer = pyrt.times(answer, value)
	}
	return answer
}

fn spread(values []Any) Any {
	mut low := pyrt.box(0)
	mut high := pyrt.box(0)
	for value in values {
		if value < low {
			low = value
		}
		if Any(high) < value {
			high = value
		}
	}
	return pyrt.minus(high, low)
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
	println(py2v_float_text1(harmonic_mean([1, 2, 4].map(Any(it)))))
	println(py2v_float_text1(harmonic_mean([0.5, 2].map(Any(it)))))
	println(pyrt.str(product([2, 3, 4].map(Any(it)))))
	println(pyrt.str(product([1.5, 2].map(Any(it)))))
	println(pyrt.str(spread([3, -2, 7].map(Any(it)))))
	println(pyrt.str(spread([0.5, -1.5].map(Any(it)))))
}
