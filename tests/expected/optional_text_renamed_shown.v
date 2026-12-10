module main

pub struct P_struct {
pub mut:
	n int
}

fn (mut self P_struct) init(n int) {
	self.n = n
}

fn (self P_struct) str() string {
	return 'P${self.n}'
}

pub fn py2v_new_p_struct(n int) P_struct {
	mut py2v_instance := P_struct{}
	py2v_instance.init(n)
	return py2v_instance
}

pub struct Node {
pub mut:
	n int
}

fn (mut self Node) init(n int) {
	self.n = n
}

fn (self Node) py2v_dunder_repr() string {
	return '_Node(${self.n})'
}

fn (self Node) str() string {
	return self.py2v_dunder_repr()
}

pub fn py2v_new_node(n int) Node {
	mut py2v_instance := Node{}
	py2v_instance.init(n)
	return py2v_instance
}

pub struct Py2v_item {
pub mut:
	n int
}

fn (mut self Py2v_item) init(n int) {
	self.n = n
}

fn (self Py2v_item) str() string {
	return 'item ${self.n}'
}

fn (self Py2v_item) py2v_dunder_repr() string {
	return 'item(${self.n})'
}

pub fn py2v_new_py2v_item(n int) Py2v_item {
	mut py2v_instance := Py2v_item{}
	py2v_instance.init(n)
	return py2v_instance
}

fn p(n int) ?P_struct {
	return if n != 0 { py2v_new_p_struct(n) } else { none }
}

fn node(n int) ?Node {
	return if n != 0 { py2v_new_node(n) } else { none }
}

fn thing(n int) ?Py2v_item {
	return if n != 0 { py2v_new_py2v_item(n) } else { none }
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

fn main() {
	println('${py2v_optional_text1(p(1))} ${py2v_optional_text1(p(0))} ${py2v_optional_text1(node(2))} ${py2v_optional_text1(node(0))} ${py2v_optional_text1(thing(3))} ${py2v_optional_text1(thing(0))}')
	println('${py2v_optional_text1(p(1))} ${py2v_optional_text1(node(2))} ${py2v_optional_repr1(node(2))} ${py2v_optional_text1(thing(3))} ${py2v_optional_repr1(thing(3))} ${py2v_optional_repr1(thing(0))}')
	println(('${py2v_optional_text1(p(4))} ${py2v_optional_text1(node(5))} ${py2v_optional_repr1(thing(6))}').str() + ' ' + ('${py2v_optional_text1(node(0))} ${py2v_optional_text1(thing(7))}').str())
	println((py2v_optional_text1([node(1), node(0)])).str() + ' ' + (py2v_optional_text1([thing(2)])).str() + ' ' + (py2v_optional_text1({
		1: thing(3)
	})).str() + ' ' + ('(' + [py2v_optional_repr1(node(4)), py2v_optional_repr1(thing(5))].join(', ') + ')').str())
	println('${py2v_optional_text1(p(1))} ${py2v_optional_text1(node(2))} ${py2v_optional_repr1(node(3))} ${py2v_optional_text1(thing(0))} ${py2v_optional_repr1(thing(4))}')
}
