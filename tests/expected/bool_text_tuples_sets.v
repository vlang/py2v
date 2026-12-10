module main

import strconv
import arrays
import pyrt

type Any = pyrt.Value

pub struct Row {
pub mut:
	flags []Any
	one   []Any
	rest  []Any
}

fn show(flags []bool) string {
	return 'flags ${py2v_bool_set_text1(flags)}'
}

fn py2v_bool_set_text1(values []bool) string {
	items := [false, true].filter(it in values).map(if it { 'True' } else { 'False' })
	return if items.len == 0 { 'set()' } else { '{' + items.join(', ') + '}' }
}

fn py2v_bool_tuple_text1(values []bool) string {
	items := values.map(if it { 'True' } else { 'False' })
	trailing := if items.len == 1 { ',' } else { '' }
	return '(' + items.join(', ') + trailing + ')'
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

fn py2v_items_text1[T](values T) []string {
	mut items := []string{}
	$if T is []bool {
		for value in values {
			items << if value { 'True' } else { 'False' }
		}
	} $else $if T is string {
		for value in values.runes() {
			items << value.str()
		}
	} $else $if T is []f64 || T is []f32 {
		for value in values {
			items << py2v_float_text1(value)
		}
	} $else $if T is []int || T is []i64 || T is []u64 || T is []u8 || T is []rune || T is []string {
		for value in values {
			items << value.str()
		}
	} $else {
		$compile_error('py2v_unsupported_starred_print: print(*values) needs a list of bool, number or str')
	}
	return items
}

fn py2v_distinct1[T](a []T) []T {
	mut b := []T{cap: a.len}
	for v in a {
		if v !in b {
			b << v
		}
	}
	return b
}

fn py2v_runtime_tuple_text1[T](values []T) string {
	mut items := []string{cap: values.len}
	for item in values {
		items << pyrt.repr(pyrt.box(item))
	}
	trailing := if items.len == 1 { ',' } else { '' }
	return '(' + items.join(', ') + trailing + ')'
}

fn main() {
	xs := [3, 1, 2]
	pair := [xs[0] > xs[1], xs[1] > xs[2]]
	mut one := [xs[0] > 2]
	many := [true, true, false]
	println('${py2v_bool_tuple_text1(pair)} ${py2v_bool_tuple_text1(one)} ${py2v_bool_tuple_text1(many)}')
	println((py2v_bool_tuple_text1(pair)).str() + ' ' + ('${py2v_bool_tuple_text1(one)}').str() + ' ' + ('${py2v_bool_tuple_text1(many)}').str() + ' ' + ('${py2v_bool_tuple_text1(pair)}').str() + ' ' + ('pair:').str() + ' ' + (py2v_bool_tuple_text1(pair)).str())
	println(('${py2v_bool_tuple_text1(pair)} and ${py2v_bool_tuple_text1(one)}').str() + ' ' + ('${py2v_bool_tuple_text1(pair)} ${py2v_bool_tuple_text1([xs[2] > 5])}').str())
	println('${py2v_bool_tuple_text1(xs.map(it > 1))} ${py2v_bool_tuple_text1(xs.map(it == 1))}')
	println('${py2v_bool_tuple_text1([xs[0] > 1, xs[0] > 5])} ${py2v_bool_tuple_text1([xs[1] < 0])}')
	println(arrays.flatten([py2v_items_text1(pair),
		[(if pair == [true, false] { 'True' } else { 'False' }).str()], [(many.len).str()]]).join(' '))
	seen := py2v_distinct1(xs.map(it > 1))
	println((py2v_bool_set_text1(seen)).str() + ' ' + (py2v_bool_set_text1(seen)).str() + ' ' + ('${py2v_bool_set_text1(seen)}').str())
	println('${py2v_bool_set_text1(py2v_distinct1([xs[0] > 9, xs[1] > 9]))} ${py2v_bool_set_text1([xs[0] > 0])}')
	println('${py2v_bool_set_text1(py2v_distinct1(xs.map(it > 5)))} ${show(py2v_distinct1([
		true,
		false,
		true,
	]))}')
	row := Row{
		flags: [true, false]
		one:   [xs[0] > 5]
		rest:  []
	}
	println((py2v_runtime_tuple_text1(row.flags)).str() + ' ' + (py2v_runtime_tuple_text1(row.one)).str() + ' ' + ('<${py2v_runtime_tuple_text1(row.rest)}>').str() + ' ' + ('${py2v_runtime_tuple_text1(row.flags)}').str() + ' ' + ('${py2v_runtime_tuple_text1(row.one)}').str())
}
