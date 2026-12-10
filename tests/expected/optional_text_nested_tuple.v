module main

import strconv
import pyrt

fn f(n int) ?int {
	return if n > 0 { n } else { none }
}

fn py2v_optional_repr1[T](value T) string {
	$if T is $option {
		return if v := value { py2v_optional_repr1(v) } else { 'None' }
	} $else $if T is $pointer {
		return py2v_optional_repr1(*value)
	} $else $if T is $array {
		mut items := []string{cap: value.len}
		for item in value {
			items << py2v_optional_repr1(item)
		}
		return '[' + items.join(', ') + ']'
	} $else $if T is $map {
		mut items := []string{cap: value.len}
		for key, item in value {
			items << py2v_optional_repr1(key) + ': ' + py2v_optional_repr1(item)
		}
		return '{' + items.join(', ') + '}'
	} $else $if T is bool {
		return if value { 'True' } else { 'False' }
	} $else $if T is $float {
		return py2v_float_text1(value)
	} $else $if T is string {
		return py2v_quoted_text1(value)
	} $else {
		$for method in T.methods {
			$if method.name == 'py2v_dunder_repr' {
				return value.py2v_dunder_repr()
			}
		}
		$if T is $struct {
			flush_stdout()
			eprintln('py2v unsupported: default Python object representation requires runtime identity')
			exit(1)
		}
		return value.str()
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

fn py2v_quoted_text1(value string) string {
	return pyrt.repr(value)
}

fn main() {
	println('(' + [py2v_optional_repr1(f(3)),
		'(' + [py2v_optional_repr1(f(-1)), py2v_optional_repr1(f(2))].join(', ') + ')'].join(', ') + ')')
	println('(' + [py2v_optional_repr1(f(1)),
		'(' + [py2v_optional_repr1(f(2)), py2v_optional_repr1(f(0))].join(', ') + ')'].join(', ') + ')')
	println('(' + [py2v_optional_repr1(f(1)),
		'(' + [py2v_optional_repr1(f(2)), py2v_optional_repr1(f(0))].join(', ') + ')',
		py2v_optional_repr1(f(3))].join(', ') + ')')
	println(('(' + [py2v_optional_repr1(f(1)), '(' + py2v_optional_repr1(f(2)) + ',)'].join(', ') + ')').str() + ' ' + ('(' + [
		'(' + [py2v_optional_repr1(f(0)), py2v_optional_repr1('a')].join(', ') + ')',
		py2v_optional_repr1(2.5),
	].join(', ') + ')').str())
	println('(' + [py2v_optional_repr1(f(1)),
		'(' + [py2v_optional_repr1(f(2)), py2v_optional_repr1(f(0))].join(', ') + ')'].join(', ') + ')')
	println('(' + [py2v_optional_repr1(f(1)),
		'(' + [py2v_optional_repr1(f(2)), py2v_optional_repr1(f(0))].join(', ') + ')'].join(', ') + ')')
}
