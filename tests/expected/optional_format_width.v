module main

pub struct Box {
pub mut:
	val int
}

fn (mut self Box) init(val int) {
	self.val = val
}

pub fn py2v_new_box(val int) Box {
	mut py2v_instance := Box{}
	py2v_instance.init(val)
	return py2v_instance
}

fn f(n int) ?int {
	return if n > 0 { n } else { none }
}

fn box(n int) ?Box {
	return if n != 0 { py2v_new_box(n) } else { none }
}

fn py2v_optional_text1[T](value T) string {
	$if T is $option {
		return if v := value { py2v_optional_text1(v) } else { 'None' }
	} $else $if T is $pointer {
		return py2v_optional_text1(*value)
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
		return value
	} $else {
		$for method in T.methods {
			$if method.name == 'str' {
				return value.str()
			}
		}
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

fn py2v_optional_percent_int_text1[T](value T) string {
	$if T is $option {
		if v := value { return v.str() }
		flush_stdout()
		eprintln('py2v unsupported: %d on None requires TypeError')
		exit(1)
	} $else {
		return value.str()
	}
}

fn py2v_optional_default_object_text1[T](value T) string {
	$if T is $option {
		if value == none { return 'None' }
	}
	flush_stdout()
	eprintln('py2v unsupported: default Python object representation requires runtime identity')
	exit(1)
}

fn main() {
	println(('${f(3):05}').str() + ' ' + ('<${f(3):5}>').str() + ' ' + ('<${f(7):-4}>').str())
	println(('${f(3):05}').str() + ' ' + ('<${f(4):5}>').str() + ' ' + ('${f(3):3}|${py2v_optional_text1(f(0))}').str())
	println(('${py2v_optional_percent_int_text1(f(3))} and ${py2v_optional_text1(f(0))}').str() + ' ' + ('<${py2v_optional_text1(f(3)):5}|${py2v_optional_text1(f(0)):-5}>').str())
	x := f(3)
	b := box(4)
	if x != none {
		println(('${x:05}').str() + ' ' + ('${x:05}').str() + ' ' + ('${py2v_optional_text1(x)}').str())
	}
	if b != none {
		println('${b.val}')
	}
}
