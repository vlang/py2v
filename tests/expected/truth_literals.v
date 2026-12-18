module main

import strconv

fn probe(label string) string {
	println(label)
	return label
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
	println(7)
	println(9)
	println(if -1 != 0 { -1 } else { 3 })
	println(if -0.0 != 0.0 { -0.0 } else { 2.5 })
	println(if -0.0 != 0.0 { 9.0 } else { -0.0 })
	println(py2v_float_text1(if 2.0 != 0.0 { 2.0 } else { 3.5 }))
	println('fallback')
	println(if true { 'True' } else { 'False' })
	println(if false { 'True' } else { 'False' })
	println(probe('run-or'))
	println('None')
	println(if !false { 'True' } else { 'False' })
	if false {
		println('bad-none')
	} else {
		println('none')
	}
	if false {
		println('bad-list')
	} else {
		println('empty-list')
	}
	for false {
		println('bad-tuple')
	}
}
