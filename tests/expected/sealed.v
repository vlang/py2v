module main

import strconv

// TODO(py2v): no V equivalent for import adt
// Provide one in python_to_v_import (types.v) or port the module.

pub struct Packet {
pub mut:
	val f64
}

fn (self Packet) str() string {
	return 'Packet(val=${py2v_float_text1(self.val)})'
}

pub struct Register {
pub mut:
	packet_2 &Packet
	value_2  int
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
	a := Register.VALUE(10)
	assert a.is_value()
	a.value()
	b := Register.PACKET(Packet{
		val: 1.3
	})
	assert b.is_packet()
	b.packet()
	println('OK')
}
