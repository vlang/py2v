module main

pub struct Node {
pub mut:
	data int
	next ?&Node
}

fn (mut self Node) init(data int) {
	self.data = data
	self.next = none
}

pub fn py2v_new_node(data int) &Node {
	mut py2v_instance := &Node{}
	py2v_instance.init(data)
	return py2v_instance
}

pub struct Stack {
pub mut:
	top ?&Node
}

fn (mut self Stack) init() {
	self.top = none
}

fn (mut self Stack) push(data int) {
	mut node := py2v_new_node(data)
	node.next = self.top
	self.top = node
}

fn (self Stack) peek() ?int {
	return if self.top != none { self.top.data } else { none }
}

pub fn py2v_new_stack() Stack {
	mut py2v_instance := Stack{}
	py2v_instance.init()
	return py2v_instance
}

fn main_func() {
	stack := py2v_new_stack()
	mut other := stack
	other.push(4)
	if stack.peek() {
		println('top ${py2v_optional_text1(stack.peek())}')
	} else {
		println('empty')
	}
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

fn main() {
	main_func()
}
