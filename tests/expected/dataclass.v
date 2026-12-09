module main

import strconv
import pyrt

pub struct Point {
pub mut:
	x     f64
	y     f64
	label string = 'origin'
}

fn (self Point) str() string {
	return 'Point(x=${py2v_float_text1(self.x)}, y=${py2v_float_text1(self.y)}, label=${pyrt.repr(pyrt.box(self.label))})'
}

pub struct Circle {
pub mut:
	center &Point
	radius f64 = 1.0
}

fn show() {
	p := Point{
		x: 1.5
		y: 2.5
	}
	println(p.x)
	println(p.label)
	c := Circle{
		center: p
		radius: 3.0
	}
	println(c.radius)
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
	show()
}
