module main

import pyrt
import strconv

pub struct Point {
pub mut:
	name  string
	value f64
	n     int  = 0
	ok    bool = false
}

fn (self Point) scaled(k f64) f64 {
	return self.value * k
}

fn (self Point) str() string {
	return 'Point(name=${pyrt.repr(pyrt.box(self.name))}, value=${py2v_float_text1(self.value)}, n=${self.n}, ok=${py2v_bool_text1(self.ok)})'
}

pub struct Result {
pub mut:
	name  string
	value f64
}

fn (self Result) str() string {
	return 'Result(name=${pyrt.repr(pyrt.box(self.name))}, value=${py2v_float_text1(self.value)})'
}

pub struct Flag {
pub mut:
	on bool
}

fn (self Flag) str() string {
	return 'Flag(on=${py2v_bool_text1(self.on)})'
}

pub struct R_struct {
pub mut:
	n int
}

fn (self R_struct) str() string {
	return 'R(n=${self.n})'
}

pub struct Hidden {
pub mut:
	n      int
	secret int = 7
}

fn (self Hidden) str() string {
	return 'Hidden(n=${self.n})'
}

pub struct Quiet {
pub mut:
	n int
}

pub struct Bag {
pub mut:
	items []int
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

fn py2v_bool_text1(value bool) string {
	return if value { 'True' } else { 'False' }
}

fn main() {
	mut p := Point{
		name:  'a'
		value: 2.5
		n:     3
		ok:    true
	}
	println(p)
	println([p])
	println('${p} and ${p}')
	println(p.str() + '!')
	println(Point{
		name:  "it's"
		value: 1e-05
		n:     -4
	})
	println(Point{
		name:  'say \"hi\"'
		value: 1e+16
	})
	println(Point{
		name:  'both \' and \"'
		value: 6.0
	})
	println(Point{
		name:  'tab\there\n'
		value: 'inf'.f64()
	})
	println(Point{
		name:  '\x00é\\'
		value: -0.0
		n:     1000000000
		ok:    true
	})
	println((Point{
		name:  ''
		value: 0.1 + 0.2
	}).str() + ' ' + (Point{
		name:  'x'
		value: f64(1) / 3
	}).str())
	println(Result{
		name:  'power'
		value: 6.0
	})
	println([Result{
		name:  'power'
		value: 6.0
	}, Result{
		name:  'x'
		value: 0.1
	}])
	println((Flag{
		on: true
	}).str() + ' ' + (Flag{
		on: false
	}).str() + ' ' + ([Flag{
		on: true
	}]).str())
	println((R_struct{
		n: 1
	}).str() + ' ' + ([R_struct{
		n: 2
	}]).str())
	println(py2v_float_text1(p.scaled(2.0)))
	p.n += 1
	p.name = 'b'
	println('${p} then ${p.n}')
	println((Hidden{
		n: 1
	}).str() + ' ' + ([Hidden{
		n:      2
		secret: 3
	}]).str() + ' ' + (Hidden{
		n: 1
	}.secret).str())
	println((Quiet{
		n: 2
	}.n).str() + ' ' + (Bag{
		items: [1, 2]
	}.items).str())
}
