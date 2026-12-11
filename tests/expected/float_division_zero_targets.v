module main

import strconv

pub struct Meter {
pub mut:
	level f64
	steps []string
}

fn (mut self Meter) init() {
	self.level = 10.0
	self.steps = []string{}
}

fn (mut self Meter) index(i int) int {
	self.steps << 'index ' + i.str()
	return i
}

fn (mut self Meter) divisor(d f64) f64 {
	self.steps << 'divisor ' + py2v_float_text1(d)
	return d
}

pub fn py2v_new_meter() Meter {
	mut py2v_instance := Meter{}
	py2v_instance.init()
	return py2v_instance
}

fn shrink(d f64) {
	mut m := py2v_new_meter()
	mut levels := [1.0, 2.0, 3.0]
	m.level = py2v_true_div1(m.level, d)
	py2v_idx1 := m.index(2)
	levels[py2v_idx1] = py2v_true_div1(levels[py2v_idx1], m.divisor(d))
	levels[levels.len - 1] /= 2.0
	println('${py2v_float_text1(m.level)} ${levels} ${m.steps}')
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

fn py2v_true_div1(a f64, b f64) f64 {
	if b == 0 {
		panic('division by zero')
	}
	return a / b
}

fn main() {
	shrink(2.0)
	shrink(4.0)
}
