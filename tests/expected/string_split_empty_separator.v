module main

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

fn probe_py(s string, sep string) ! {
	mut py2v_err_3 := ?IError(none)
	py2v_try_3: for {
		println(pyrt.str(pyrt.box((py2v_string_split1(s, sep, -1, false) or {
			py2v_err_3 = IError(Py2vErrorValueError{ data: Py2vErrorData{ args: Py2vErrorArgs{ values: [Py2vErrorArg(err.msg())] } } })
			break py2v_try_3
		}))))
		break
	}
	if py2v_raised_3 := py2v_err_3 {
		if py2v_raised_3 is Py2vErrorValueError {
			println('caught')
		} else {
			return py2v_raised_3
		}
	}
}

fn last_py(s string, sep string) ![]string {
	return py2v_string_split1(s, sep, 1, true) or { return IError(Py2vErrorValueError{ data: Py2vErrorData{ args: Py2vErrorArgs{ values: [Py2vErrorArg(err.msg())] } } }) }
}

fn py2v_string_split1(text string, sep string, limit i64, from_right bool) ![]string {
	if sep == '' {
		return error('empty separator')
	}
	n := if limit < 0 || limit >= i64(text.len) { 0 } else { int(limit) + 1 }
	return if from_right { text.rsplit_nth(sep, n).reverse() } else { text.split_nth(sep, n) }
}

fn py2v_entry1() ! {
	probe_py('abc', '')!
	probe_py('a,b', ',')!
	mut py2v_err_2 := ?IError(none)
	py2v_try_2: for {
		println(last_py('a,b,c', '') or {
			py2v_err_2 = err
			break py2v_try_2
		})
		break
	}
	if py2v_raised_2 := py2v_err_2 {
		if py2v_raised_2 is Py2vErrorValueError {
			error := py2v_bind_exception1(py2v_raised_2)
			println('outer ${error}')
		} else {
			return py2v_raised_2
		}
	}
	println(last_py('a,b,c', ',')!)
	mut py2v_err_1 := ?IError(none)
	py2v_try_1: for {
		println(pyrt.str(pyrt.box((py2v_string_split1('abc', '', -1, false) or {
			py2v_err_1 = IError(Py2vErrorValueError{ data: Py2vErrorData{ args: Py2vErrorArgs{ values: [Py2vErrorArg(err.msg())] } } })
			break py2v_try_1
		}))))
		break
	}
	if py2v_raised_1 := py2v_err_1 {
		if py2v_raised_1 is Py2vErrorValueError {
			error := py2v_bind_exception1(py2v_raised_1)
			println('constant ${error}')
		} else {
			return py2v_raised_1
		}
	}
}

fn main() {
	py2v_entry1() or { py2v_uncaught_exception1(err) }
}
