module main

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

struct Py2vErrorIndexError {
	Error
	data Py2vErrorData
}

fn (err Py2vErrorIndexError) msg() string {
	return err.data.str()
}

fn py2v_bind_exception1(err IError) Py2vErrorData {
	return match err {
		Py2vErrorIndexError { Py2vErrorData{ ...err.data, original: IError(err) } }
		else { panic(err) }
	}
}

@[noreturn]
fn py2v_uncaught_exception1(err IError) {
	class_name := match err {
		Py2vErrorIndexError { 'IndexError' }
		else { panic(err) }
	}
	message := err.msg()
	eprintln(if message == '' { class_name } else { class_name + ': ' + message })
	exit(1)
}

fn first_py(mut values []int) !int {
	return py2v_list_pop_checked1[int](mut values, 0) or { return IError(Py2vErrorIndexError{ data: Py2vErrorData{ args: Py2vErrorArgs{ values: [Py2vErrorArg(err.msg())] } } }) }
}

fn safe_first_py(mut values []int) !int {
	mut py2v_err_1 := ?IError(none)
	py2v_try_1: for {
		return first_py(mut values) or {
			py2v_err_1 = err
			break py2v_try_1
		}
	}
	if py2v_raised_1 := py2v_err_1 {
		if py2v_raised_1 is Py2vErrorIndexError {
			error := py2v_bind_exception1(py2v_raised_1)
			println('caught ${error}')
			return -1
		} else {
			return py2v_raised_1
		}
	} else {
		panic('unreachable try completion')
	}
}

fn take_py(mut values []int, index int) !int {
	mut item := 0
	mut py2v_err_2 := ?IError(none)
	py2v_try_2: for {
		item = (py2v_list_pop_checked1[int](mut values, index) or {
			py2v_err_2 = IError(Py2vErrorIndexError{ data: Py2vErrorData{ args: Py2vErrorArgs{ values: [Py2vErrorArg(err.msg())] } } })
			break py2v_try_2
		})
		break
	}
	if py2v_raised_2 := py2v_err_2 {
		if py2v_raised_2 is Py2vErrorIndexError {
			error := py2v_bind_exception1(py2v_raised_2)
			println('caught ${error}')
			return -1
		} else {
			return py2v_raised_2
		}
	}
	return item
}

fn top_py(mut stack []string) !string {
	mut py2v_err_3 := ?IError(none)
	py2v_try_3: for {
		return py2v_list_pop_checked1[string](mut stack, -1) or {
			py2v_err_3 = IError(Py2vErrorIndexError{ data: Py2vErrorData{ args: Py2vErrorArgs{ values: [Py2vErrorArg(err.msg())] } } })
			break py2v_try_3
		}
	}
	if py2v_raised_3 := py2v_err_3 {
		if py2v_raised_3 is Py2vErrorIndexError {
			return 'empty'
		} else {
			return py2v_raised_3
		}
	} else {
		panic('unreachable try completion')
	}
}

fn py2v_list_pop_checked1[T](mut items []T, index int) !T {
	position := if index < 0 { items.len + index } else { index }
	if position < 0 || position >= items.len {
		message := if items.len == 0 { 'pop from empty list' } else { 'pop index out of range' }
		return error(message)
	}
	value := items[position]
	items.delete(position)
	return value
}

fn py2v_entry1() ! {
	mut nothing := []int{}
	println(safe_first_py(mut nothing)!)
	println(safe_first_py(mut [7, 8])!)
	println(take_py(mut [1, 2, 3], 5)!)
	println(take_py(mut [1, 2, 3], -4)!)
	println(take_py(mut [1, 2, 3], -3)!)
	println(take_py(mut nothing, 0)!)
	mut no_words := []string{}
	println([(top_py(mut no_words)!).str(), (top_py(mut ['x', 'y'])!).str()].join(' '))
}

fn main() {
	py2v_entry1() or { py2v_uncaught_exception1(err) }
}
