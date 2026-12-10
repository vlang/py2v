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

pub struct Chain {
pub mut:
	head ?&Node
}

fn (mut self Chain) init() {
	self.head = none
}

fn (mut self Chain) add(value int) {
	mut node := py2v_new_node(value)
	node.next = self.head
	self.head = node
}

fn (self Chain) first() ?&Node {
	return self.head
}

fn (mut self Chain) clear() {
	self.head = none
}

pub fn py2v_new_chain() Chain {
	mut py2v_instance := Chain{}
	py2v_instance.init()
	return py2v_instance
}

fn describe(node ?&Node) string {
	if node == none {
		return 'empty'
	}
	return '${node.value} then ${py2v_optional_text1(node.next)}'
}

fn total(py2v_node_in1 ?&Node) int {
	mut node := py2v_node_in1
	mut result := 0
	for node != none {
		py2v_old2 := result
		py2v_aug_result3 := py2v_integer_add1(py2v_old2, node.value, 'optional_fields_guessed_reads.py:38', 'addition')
		result = py2v_aug_result3
		node = node.next
	}
	return result
}

fn build(count int) ?&Node {
	mut cursor := ?&Node(none)
	py2v_range_stop4 := int(count)
	for step in int(0) .. py2v_range_stop4 {
		mut node := py2v_new_node(step)
		node.next = cursor
		cursor = node
	}
	return cursor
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

fn py2v_absent1[T](value ?&T) bool {
	return value == none
}

fn py2v_some1[T](value ?&T, attr string) &T {
	return value or {
		flush_stdout()
		eprintln("AttributeError: 'NoneType' object has no attribute '${attr}'")
		exit(1)
	}
}

fn py2v_same1[T](a ?&T, b ?&T) bool {
	x := a or { return b == none }
	y := b or { return false }
	return voidptr(x) == voidptr(y)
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
	mut chain := py2v_new_chain()
	println((describe(chain.head)).str() + ' ' + (total(chain.head)).str() + ' ' + (if chain.first() == none {
		'True'
	} else {
		'False'
	}).str() + ' ' + (if py2v_absent1(chain.head) { 'True' } else { 'False' }).str())
	chain.add(1)
	chain.add(2)
	println((describe(chain.head)).str() + ' ' + (total(chain.first())).str() + ' ' + (py2v_optional_text1(py2v_some1(chain.head, 'next').next)).str() + ' ' + (py2v_optional_text1(chain.head)).str())
	held := [chain.head, py2v_some1(chain.head, 'next').next,
		py2v_some1(py2v_some1(chain.head, 'next').next, 'next').next]
	println((py2v_optional_text1(held)).str() + ' ' + (if py2v_same1(held[0], chain.head) {
		'True'
	} else {
		'False'
	}).str() + ' ' + (if py2v_same1(held[1], py2v_some1(chain.head, 'next').next) {
		'True'
	} else {
		'False'
	}).str() + ' ' + (if held[2] == none { 'True' } else { 'False' }).str())
	last := py2v_some1(chain.head, 'next').next
	chain.clear()
	println((describe(chain.head)).str() + ' ' + (if chain.head == none { 'True' } else { 'False' }).str() + ' ' + (if chain.first() == none {
		'True'
	} else {
		'False'
	}).str() + ' ' + (py2v_optional_text1(last)).str() + ' ' + (py2v_optional_text1(py2v_some1(last, 'next').next)).str())
	chain.add(5)
	println((py2v_optional_text1(chain.head)).str() + ' ' + (if py2v_absent1(py2v_some1(chain.head, 'next').next) {
		'True'
	} else {
		'False'
	}).str() + ' ' + (if py2v_same1(chain.head, last) { 'True' } else { 'False' }).str() + ' ' + (describe(chain.first())).str())
	built := build(3)
	println((py2v_optional_text1(built)).str() + ' ' + (py2v_optional_text1(py2v_some1(built, 'next').next)).str() + ' ' + (total(built)).str() + ' ' + (describe(built)).str() + ' ' + (py2v_optional_text1(build(0))).str() + ' ' + (describe(build(0))).str())
}
