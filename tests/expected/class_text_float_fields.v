module main

import strconv

pub struct Reading {
pub mut:
	label int
	value f64
	scale f64 = 1.0
}

fn (self Reading) doubled() f64 {
	return self.value * 2
}

fn (self Reading) str() string {
	return 'Reading(label=${self.label}, value=${py2v_float_text1(self.value)}, scale=${py2v_float_text1(self.scale)})'
}

pub struct Span {
pub mut:
	low  f64
	high f64
}

fn (self Span) str() string {
	return 'Span(low=${py2v_float_text1(self.low)}, high=${py2v_float_text1(self.high)})'
}

pub struct Gauge {
pub mut:
	level f64
}

fn (self Gauge) str() string {
	return 'Gauge(level=${py2v_float_text1(self.level)})'
}

pub struct Price {
pub mut:
	amount f64
}

fn (self Price) str() string {
	return 'Price(amount=${py2v_float_field_text1(self.amount)})'
}

fn reading_of(volts f64, amps f64) Reading {
	return Reading{
		label: 1
		value: volts * amps
	}
}

fn span_of(width f64) Span {
	start := 0.5
	return Span{
		low:  start
		high: start + width
	}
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

fn py2v_float_field_text1(value f64) string {
	text := py2v_float_text1(value)
	if text.ends_with('.0') || text.contains('e+') {
		panic('py2v_unsupported_class_text_float_origin: a float field holds an integral value, which Python prints without .0 if it is an int')
	}
	return text
}

fn main() {
	base := 6.0
	println((Reading{
		label: 2
		value: base
	}).str() + ' ' + (Reading{
		label: 3
		value: 2.0
		scale: 10.0
	}).str())
	println('${reading_of(2.0, 3.0)} ${[reading_of(4.0, 1.5)]}')
	println('${span_of(2.0)} ${[span_of(1.0)]}')
	mut g := Gauge{
		level: 1.0
	}
	g.level += 1
	g.level = g.level / 4
	println(g.str() + ' ' + (Gauge{
		level: 0.5 * 4
	}).str())
	prices := [Price{
		amount: 2.25
	}, Price{
		amount: 3
	}, Price{
		amount: 'inf'.f64()
	}]
	println((prices[0]).str() + ' ' + (prices[2]).str() + ' ' + (if prices[0] == Price{
		amount: 2.25
	} {
		'True'
	} else {
		'False'
	}).str())
}
