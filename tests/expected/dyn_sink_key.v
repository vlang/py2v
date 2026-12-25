module main

import pyrt

type Any = pyrt.Value

const colors = {
	'Black': 0
	'Brown': 1
	'Red':   2
}

type Py2vErrorArg = bool | i64 | string

fn (arg Py2vErrorArg) str() string {
	return match arg {
		bool {
			if arg { 'True' } else { 'False' }
		}
		i64 { arg.str() }
		string { arg }
	}
}

struct Py2vErrorArgs {
	values []Py2vErrorArg
}

fn (args Py2vErrorArgs) str() string {
	mut parts := []string{cap: args.values.len}
	for value in args.values {
		if value is string {
			quote := if value.contains('\x27') && !value.contains('\x22') { '\x22' } else { '\x27' }
			escaped := value.replace('\\', '\\\\').replace('\n', '\\n').replace('\r', '\\r').replace('\t', '\\t').replace(quote, '\\' + quote)
			parts << quote + escaped + quote
		} else {
			parts << value.str()
		}
	}
	suffix := if parts.len == 1 { ',)' } else { ')' }
	return '(' + parts.join(', ') + suffix
}

struct Py2vErrorData {
	args     Py2vErrorArgs
	original ?IError
	cause    ?IError
}

fn (data Py2vErrorData) str() string {
	if data.args.values.len > 1 {
		return data.args.str()
	}
	value := data.args.values[0] or { return '' }
	return value.str()
}

struct Py2vErrorValueError {
	Error
	data Py2vErrorData
}

fn (err Py2vErrorValueError) msg() string {
	return err.data.str()
}

fn py2v_bind_exception1(err IError) Py2vErrorData {
	return match err {
		Py2vErrorValueError { Py2vErrorData{ ...err.data, original: IError(err) } }
		else { panic(err) }
	}
}

@[noreturn]
fn py2v_uncaught_exception1(err IError) {
	class_name := match err {
		Py2vErrorValueError { 'ValueError' }
		else { panic(err) }
	}
	message := err.msg()
	eprintln(if message == '' { class_name } else { class_name + ': ' + message })
	exit(1)
}

fn digits_py(bands []Any) !string {
	mut out := ''
	for color in bands {
		if !pyrt.has(pyrt.box(colors), color) {
			return IError(Py2vErrorValueError{ data: Py2vErrorData{ args: Py2vErrorArgs{ values: [Py2vErrorArg(pyrt.str(color) + ' is not a color')] } } })
		}
		out = out + (py2v_map_get1[string, int](colors, pyrt.to_str(color))).str()
	}
	return out
}

fn tally(keys []Any) int {
	mut counts := {
		'a': 0
		'b': 0
	}
	for k in keys {
		if (pyrt.type_name(k) in ['str']) {
			mut py2v_container1 := &counts
			py2v_index2 := py2v_map_key1(*py2v_container1, pyrt.to_str(k))
			py2v_old3 := (*py2v_container1)[py2v_index2]
			py2v_aug_result4 := py2v_integer_add1(py2v_old3, 1, 'dyn_sink_key.py:19', 'addition')
			(*py2v_container1)[py2v_index2] = py2v_aug_result4
		}
	}
	return int(py2v_integer_mul1(py2v_map_get1[string, int](counts, 'a'), 10, 'dyn_sink_key.py:20', 'multiplication')) + py2v_map_get1[string, int](counts, 'b')
}

fn py2v_map_get1[K, V](m map[K]V, key K) V {
	if value := m[key] { return value }
	pyrt.fail(pyrt.key_error(pyrt.box(key)))
}

fn py2v_map_key1[K, V](m map[K]V, key K) K {
	if key !in m { pyrt.fail(pyrt.key_error(pyrt.box(key))) }
	return key
}

@[noreturn]
fn py2v_integer_overflow1(site string, operation string) {
	flush_stdout()
	eprintln('py2v_integer_overflow: ${site}: ${operation} exceeds the V int range')
	exit(1)
}

@[inline]
fn py2v_integer_add1(a int, b int, site string, operation string) int {
	max := int(9223372036854775807)
	min := -max - 1
	if (b > 0 && a > max - b) || (b < 0 && a < min - b) { py2v_integer_overflow1(site, operation) }
	return a + b
}

@[inline]
fn py2v_integer_mul1(a int, b int, site string, operation string) int {
	max := int(9223372036854775807)
	min := -max - 1
	if (a > 0 && ((b > 0 && a > max / b) || b < min / a)) || (a < 0 && ((b > 0 && a < min / b) || (b < 0 && a < max / b))) {
		py2v_integer_overflow1(site, operation)
	}
	return a * b
}

fn py2v_entry1() ! {
	println(digits_py(['Brown', 'Red', 'Black'].map(Any(it)))!)
	mut py2v_err_1 := ?IError(none)
	py2v_try_1: for {
		println(digits_py([pyrt.box('Red'), pyrt.box(5)].map(Any(it))) or {
			py2v_err_1 = err
			break py2v_try_1
		})
		break
	}
	if py2v_raised_1 := py2v_err_1 {
		if py2v_raised_1 is Py2vErrorValueError {
			e := py2v_bind_exception1(py2v_raised_1)
			println(e)
		} else {
			return py2v_raised_1
		}
	}
	println(tally([pyrt.box('a'), pyrt.box('b'), pyrt.box('a'), pyrt.box(3)].map(Any(it))))
	println(py2v_map_get1[string, int](colors, 'Red'))
}

fn main() {
	py2v_entry1() or { py2v_uncaught_exception1(err) }
}
