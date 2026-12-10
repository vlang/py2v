module main

pub struct Node {
pub mut:
	value int
	next  ?&Node
}

fn (mut self Node) init(value int) {
	self.value = value
	self.next = none
}

fn (self &Node) py2v_dunder_repr() string {
	return 'Node(${self.value})'
}

fn (self &Node) str() string {
	return self.py2v_dunder_repr()
}

pub fn py2v_new_node(value int) &Node {
	mut py2v_instance := &Node{}
	py2v_instance.init(value)
	return py2v_instance
}

pub struct Leaf {
pub mut:
	name   string
	parent ?&Leaf
}

fn (mut self Leaf) init(name string) {
	self.name = name
	self.parent = none
}

fn (self &Leaf) str() string {
	return 'leaf ${self.name}'
}

pub fn py2v_new_leaf(name string) &Leaf {
	mut py2v_instance := &Leaf{}
	py2v_instance.init(name)
	return py2v_instance
}

pub struct Pair {
pub mut:
	key   int
	other ?&Pair
}

fn (mut self Pair) init(key int) {
	self.key = key
	self.other = none
}

fn (self &Pair) py2v_dunder_repr() string {
	return 'Pair(' + (self.key).str() + ')'
}

pub fn py2v_new_pair(key int) &Pair {
	mut py2v_instance := &Pair{}
	py2v_instance.init(key)
	return py2v_instance
}

fn main_func() {
	mut node := py2v_new_node(1)
	node.next = py2v_new_node(2)
	println((node.str()).str() + ' ' + (node.str()).str() + ' ' + (py2v_optional_repr1(node)).str() + ' ' + ('<${node.str()}>').str() + ' ' + ('${node.str()}').str())
	println(('[' + [node].map(it.py2v_dunder_repr()).join(', ') + ']').str() + ' ' + (py2v_optional_text1(node.next)).str() + ' ' + ('${py2v_optional_repr1(node)}').str() + ' ' + (py2v_optional_text1(py2v_some1(node.next, 'next').next)).str())
	mut leaf := py2v_new_leaf('a')
	leaf.parent = py2v_new_leaf('b')
	println((leaf.str()).str() + ' ' + (leaf.str()).str() + ' ' + ('[${leaf.str()}]').str() + ' ' + ('${leaf.str()}!').str() + ' ' + (py2v_optional_text1(leaf.parent)).str())
	pair := py2v_new_pair(3)
	println((py2v_optional_text1(pair)).str() + ' ' + (py2v_optional_text1(pair)).str() + ' ' + ('(${py2v_optional_text1(pair)})').str())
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

fn py2v_some1[T](value ?&T, attr string) &T {
	return value or {
		flush_stdout()
		eprintln("AttributeError: 'NoneType' object has no attribute '${attr}'")
		exit(1)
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
