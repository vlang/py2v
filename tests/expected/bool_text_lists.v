module main

import math
import pyrt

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

fn evens(n int) []bool {
	return py2v_range_array1(0, py2v_range_bound1(n), 1).map(math.modulo_floored[int](it, 2) == 0)
}

fn show(flags []bool) string {
	return 'flags ' + py2v_container_text1(flags)
}

fn describe(grid [][]bool) string {
	return grid.map(py2v_container_text1(it)).join('\n')
}

@[inline]
fn py2v_range_bound1[T](value T) int {
	$if T is $int || T is bool {
		return int(value)
	} $else $if T is $sumtype {
		$for variant in T.variants {
			$if variant is $int || variant is bool {
				if value is variant {
					return int(value)
				}
			}
		}
		panic('TypeError: range needs integer bounds')
	} $else {
		$compile_error('py2v_unsupported_range_bound: range needs integer bounds')
	}
}

fn py2v_range_array1(start int, stop int, step int) []int {
	if step == 0 {
		panic('ValueError: range() arg 3 must not be zero')
	}
	mut values := []int{}
	for current := start; if step > 0 { current < stop } else { current > stop }; current += step {
		values << current
		if step > 0 {
			if u64(step) >= u64(stop) - u64(current) { break }
		} else if u64(0) - u64(step) >= u64(current) - u64(stop) {
			break
		}
	}
	return values
}

fn py2v_container_text1[T](value T) string {
	$if T is bool {
		return if value { 'True' } else { 'False' }
	} $else $if T is int || T is i64 || T is u64 {
		return value.str()
	} $else $if T is string {
		return py2v_quoted_text1(value)
	} $else $if T is $array {
		mut items := []string{cap: value.len}
		for item in value {
			items << py2v_container_text1(item)
		}
		return '[' + items.join(', ') + ']'
	} $else $if T is $map {
		mut items := []string{cap: value.len}
		for key, item in value {
			items << py2v_container_text1(key) + ': ' + py2v_container_text1(item)
		}
		return '{' + items.join(', ') + '}'
	} $else {
		$compile_error('py2v_unsupported_container_text: Python text of a list or dict needs bool, int or str items')
	}
}

fn py2v_bool_text1(value bool) string {
	return if value { 'True' } else { 'False' }
}

fn py2v_entry1() ! {
	xs := [1, 2, 3]
	println(py2v_container_text1(xs.map(it > 1)))
	println('compare: ${py2v_container_text1(xs.map(it == 2))} ${xs.len}')
	flags := xs.map(it < 3)
	text := py2v_container_text1(flags)
	println(text.str() + ' ' + (text.len_utf8()).str() + ' ' + (if text == '[True, True, False]' {
		'True'
	} else {
		'False'
	}).str())
	println(('${py2v_container_text1(flags)}').str() + ' ' + ('${py2v_container_text1(flags)}').str() + ' ' + ('${py2v_container_text1(flags)}').str() + ' ' + ('<${py2v_container_text1(xs.map(it > 2))}>').str())
	println(('${py2v_container_text1(flags)}|${py2v_container_text1(flags)}').str() + ' ' + ('<${py2v_container_text1(flags)}>').str() + ' ' + ('[${py2v_container_text1(flags):22}]').str())
	println(('${py2v_container_text1(flags)} and ${py2v_container_text1[[]bool]([true])}').str() + ' ' + ('${py2v_container_text1(evens(2))}').str() + ' ' + ('${py2v_container_text1(flags)}').str())
	println('${show([false, true])} ${show([])}')
	println(py2v_container_text1(evens(3)) + '!')
	grid := [[true, false], [false, true]]
	println((py2v_container_text1(grid)).str() + ' ' + ('${py2v_container_text1(grid)}').str())
	println(describe(grid))
	println(grid.map(py2v_container_text1(it)))
	for row in grid {
		println(('row ${py2v_container_text1(row)}').str() + ' ' + (py2v_container_text1(row)).str())
	}
	mut seen := map[int]bool{}
	seen[3] = true
	seen[1] = false
	println((py2v_container_text1(seen)).str() + ' ' + ('${py2v_container_text1(seen)}').str())
	votes := {
		true:  2
		false: 1
	}
	println('${py2v_container_text1(votes)} ${py2v_container_text1(votes)}')
	table := {
		0: [true]
		1: [false, true]
	}
	println((py2v_container_text1(table)).str() + ' ' + ('${py2v_container_text1(table)}').str())
	println(py2v_container_text1((fn () map[int]bool {
		mut result := map[int]bool{}
		for n in []int{len: 4, init: index} {
			result[n] = n > 1
		}
		return result
	}())))
	mut empty := []bool{}
	println((py2v_container_text1(empty)).str() + ' ' + ('${py2v_container_text1(empty)}').str())
	empty << xs[0] > 0
	println(py2v_container_text1(empty))
	mut py2v_err_1 := ?IError(none)
	py2v_try_1: for {
		py2v_err_1 = IError(Py2vErrorValueError{ data: Py2vErrorData{ args: Py2vErrorArgs{ values: [Py2vErrorArg('bad ${py2v_container_text1(flags)}')] } } })
		break py2v_try_1
	}
	if py2v_raised_1 := py2v_err_1 {
		if py2v_raised_1 is Py2vErrorValueError {
			error := py2v_bind_exception1(py2v_raised_1)
			println(error)
		} else {
			return py2v_raised_1
		}
	}
	println('${py2v_container_text1[[]bool]([xs[0] > 1, xs[1] > 1])} first: ${py2v_container_text1[[][]bool]([[xs[2] == 2]])} ${pyrt.str(pyrt.box([
		(xs[0] in xs),
		xs[1] > 5,
	]))}')
	println((py2v_container_text1[[]bool]([xs[0] > 1, xs[1] > 1])).str() + ' ' + ('${py2v_container_text1[[][]bool]([
		[xs[2] == 2],
		[xs[0] < 0],
	])}').str())
	words := ['a', 'b']
	println((py2v_container_text1[[]bool]([words[0] == 'a', words[1] == 'a'])).str() + ' ' + (py2v_container_text1(words.map(it == 'b'))).str())
	println(flags.map(py2v_bool_text1(it)).join(', '))
	println(('[1, 0]').str() + ' ' + ("['True', 'false']").str() + ' ' + ('{1: 0}').str())
}

fn main() {
	py2v_entry1() or { py2v_uncaught_exception1(err) }
}
