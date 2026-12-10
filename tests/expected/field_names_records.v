module main

import pyrt
import strconv

pub struct Point {
pub mut:
	x_2   int
	y     int    = 0
	x     int    = -1
	label string = 'p'
}

fn (self Point) str() string {
	return 'Point(X=${self.x_2}, Y=${self.y}, x=${self.x}, Label=${pyrt.repr(pyrt.box(self.label))})'
}

pub struct Size {
pub mut:
	w int
	h f64
}

fn (self Size) str() string {
	return 'Size(W=${self.w}, H=${py2v_float_text1(self.h)})'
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
	p := Point{
		x_2: 3
		y:   4
	}
	q := Point{
		x_2:   1
		label: 'q'
	}
	println(p)
	println(q.str() + ' ' + (q.str()).str() + ' ' + (if p == Point{
		x_2: 3
		y:   4
	} {
		'True'
	} else {
		'False'
	}).str())
	println('${p.x_2 + p.y} ${q.x_2} ${q.x} ${q.label}')
	s := Size{
		w: 3
		h: 2.5
	}
	println('${s} ${s.w * s.h}')
	println(Size{
		w: 5
		h: 1.0
	})
}
