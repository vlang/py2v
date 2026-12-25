module main

import pyrt
import strconv

type Any = pyrt.Value

fn local_text() {
	records := map[string]string{
		'title': 'ada'
	}
	println((records['title'] or { '' }).to_upper())
}

fn nested_int() {
	records := map[int]map[string]string{
		1: {
			'title': 'bea'
		}
	}
	println(py2v_map_get1[string, string](records[py2v_map_key1(records, 1)], 'title').to_upper())
}

fn nested_lookup() {
	records := map[string]map[string]string{
		'entry': {
			'title': 'gia'
		}
	}
	row := records[py2v_map_key1(records, 'entry')]
	println((row['title'] or { '' }).to_upper())
}

fn shared_value() {
	original := {
		'count': 1
	}
	mut records := map[string]map[string]int{
		'row': original
	}
	records[py2v_map_key1(records, 'row')]['count'] = 2
	println(py2v_map_get1[string, int](original, 'count'))
}

fn bare_parameter_py(records map[string]string) ! {
	println(pyrt.str(pyrt.call_method(pyrt.box(py2v_map_get1[string, string](records, 'title')), 'upper', [])!))
}

fn explicit_runtime_py(records map[string]Any) ! {
	println(pyrt.str(pyrt.call_method(pyrt.box(Any(pyrt.map_get(records, 'title', pyrt.box('')))), 'upper', [])!))
}

fn runtime_local(value Any) Any {
	records := map[string]Any{
		'entry': pyrt.box(value)
	}
	return Any(pyrt.map_get(records, 'entry', pyrt.box('')))
}

fn empty_runtime() map[string]Any {
	mut records := map[string]Any{}
	records['title'] = 'ivy'
	return records
}

fn declared_float() {
	records := map[string]f64{
		'value': 1.5
	}
	println(py2v_float_text1(py2v_map_get1[string, f64](records, 'value')))
}

fn rebound() {
	mut records := map[string]Any{
		'title': pyrt.box('jay')
	}
	records = {
		'title': 'kay'
	}
	println(pyrt.str(py2v_map_get1[string, Any](records, 'title')))
}

fn bare_return() map[string]string {
	return {
		'title': 'eli'
	}
}

fn py2v_map_key1[K, V](m map[K]V, key K) K {
	if key !in m { pyrt.fail(pyrt.key_error(pyrt.box(key))) }
	return key
}

fn py2v_map_get1[K, V](m map[K]V, key K) V {
	if value := m[key] { return value }
	pyrt.fail(pyrt.key_error(pyrt.box(key)))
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

fn py2v_entry1() ! {
	local_text()
	nested_int()
	nested_lookup()
	shared_value()
	bare_parameter_py(map[string]string{
		'title': 'cat'
	})!
	explicit_runtime_py(map[string]Any{
		'title': 'dot'
	})!
	println(pyrt.str(runtime_local('hop')))
	println(pyrt.str(pyrt.call_method(pyrt.box(Any(pyrt.map_get(empty_runtime(), 'title', pyrt.box('')))), 'upper', [])!))
	declared_float()
	rebound()
	println(pyrt.str(pyrt.call_method(pyrt.box(py2v_map_get1[string, string](bare_return(), 'title')), 'upper', [])!))
}

fn main() {
	py2v_entry1() or { pyrt.fail(err) }
}
