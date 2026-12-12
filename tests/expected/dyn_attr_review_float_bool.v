module main

import strconv
import pyrt

type Any = pyrt.Value

pub struct C_struct {
pub mut:
	x Any
	y Any
}

fn (mut self C_struct) init() {
	self.x = pyrt.none_
	self.y = pyrt.none_
}

fn (mut self C_struct) put() {
	self.x = 2.5
	self.y = true
}

fn (self C_struct) number() f64 {
	return pyrt.to_exact_float(self.x)
}

fn (self C_struct) flag() bool {
	return pyrt.to_bool(self.y)
}

pub fn py2v_new_c_struct() C_struct {
	mut py2v_instance := C_struct{}
	py2v_instance.init()
	return py2v_instance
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
	mut c := py2v_new_c_struct()
	c.put()
	println([(py2v_float_text1(c.number())).str(), (if c.flag() { 'True' } else { 'False' }).str()].join(' '))
}
