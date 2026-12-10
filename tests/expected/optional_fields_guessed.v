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

pub struct Stack {
pub mut:
	top  ?&Node
	size int
}

fn (mut self Stack) init() {
	self.top = none
	self.size = 0
}

fn (mut self Stack) push(value int) {
	mut node := py2v_new_node(value)
	node.next = self.top
	self.top = node
	self.size += 1
}

fn (mut self Stack) pop() int {
	node := self.top
	self.top = py2v_some1(node, 'next').next
	self.size -= 1
	return py2v_some1(node, 'value').value
}

fn (self Stack) peek() int {
	return py2v_some1(self.top, 'value').value
}

fn (self Stack) total() int {
	mut result := 0
	mut cur := ?&Node(none)
	cur = self.top
	for cur != none {
		py2v_old1 := result
		py2v_aug_result2 := py2v_integer_add1(py2v_old1, cur.value, 'optional_fields_guessed.py:34', 'addition')
		result = py2v_aug_result2
		cur = cur.next
	}
	return result
}

pub fn py2v_new_stack() Stack {
	mut py2v_instance := Stack{}
	py2v_instance.init()
	return py2v_instance
}

pub struct Queue {
pub mut:
	front ?&Node
	back  ?&Node
}

fn (mut self Queue) init() {
	self.front = none
	self.back = none
}

fn (mut self Queue) put(value int) {
	node := py2v_new_node(value)
	if self.back == none {
		self.front = node
		self.back = node
	} else {
		py2v_some1(self.back, 'next').next = node
		self.back = node
	}
}

fn (mut self Queue) get() int {
	node := self.front
	self.front = py2v_some1(node, 'next').next
	if self.front == none {
		self.back = none
	}
	return py2v_some1(node, 'value').value
}

fn (self Queue) size() int {
	mut count := 0
	mut node := ?&Node(none)
	node = self.front
	for node != none {
		count = py2v_integer_add1(count, 1, 'optional_fields_guessed.py:63', 'addition')
		node = node.next
	}
	return count
}

pub fn py2v_new_queue() Queue {
	mut py2v_instance := Queue{}
	py2v_instance.init()
	return py2v_instance
}

fn main_func() {
	mut stack := py2v_new_stack()
	println((if py2v_absent1(stack.top) { 'True' } else { 'False' }).str() + ' ' + (stack.size).str() + ' ' + (stack.total()).str() + ' ' + (py2v_optional_text1(stack.top)).str())
	for i in int(0) .. int(4) {
		stack.push(i * 10)
	}
	println((stack.peek()).str() + ' ' + (stack.total()).str() + ' ' + (stack.size).str() + ' ' + (py2v_some1(py2v_some1(stack.top, 'next').next, 'value').value).str())
	mut first := stack.top
	println((if py2v_same1(first, stack.top) { 'True' } else { 'False' }).str() + ' ' + (if py2v_same1(py2v_some1(first, 'next').next, py2v_some1(stack.top, 'next').next) {
		'True'
	} else {
		'False'
	}).str() + ' ' + (if py2v_same1(py2v_some1(first, 'next').next, first) {
		'True'
	} else {
		'False'
	}).str())
	println((if py2v_same1(first, stack.top) { 'True' } else { 'False' }).str() + ' ' + (if py2v_same1(py2v_some1(first, 'next').next, py2v_some1(stack.top, 'next').next) {
		'True'
	} else {
		'False'
	}).str() + ' ' + (if py2v_same1(py2v_some1(first, 'next').next, first) {
		'True'
	} else {
		'False'
	}).str() + ' ' + (if !py2v_same1(first, stack.top) { 'True' } else { 'False' }).str())
	println((py2v_optional_text1(stack.top)).str() + ' ' + (py2v_optional_text1(py2v_some1(first, 'next').next)).str() + ' ' + ('<${py2v_optional_text1(py2v_some1(py2v_some1(first, 'next').next, 'next').next)}>').str() + ' ' + (py2v_optional_text1(first)).str())
	println((stack.pop()).str() + ' ' + (stack.pop()).str() + ' ' + (stack.peek()).str() + ' ' + (if py2v_some1(py2v_some1(stack.top, 'next').next, 'next').next == none {
		'True'
	} else {
		'False'
	}).str())
	py2v_some1(first, 'value').value = 99
	println((stack.total()).str() + ' ' + (py2v_some1(py2v_some1(first, 'next').next, 'value').value).str() + ' ' + (py2v_optional_text1(py2v_some1(first, 'next').next)).str())
	println((stack.pop()).str() + ' ' + (stack.pop()).str() + ' ' + (if py2v_absent1(stack.top) {
		'True'
	} else {
		'False'
	}).str() + ' ' + (stack.size).str())
	mut queue := py2v_new_queue()
	for word in ['a', 'b', 'c'] {
		queue.put(word.len_utf8() + queue.size())
	}
	println((queue.get()).str() + ' ' + (queue.get()).str() + ' ' + (if py2v_same1(queue.front, queue.back) {
		'True'
	} else {
		'False'
	}).str() + ' ' + (if py2v_some1(queue.back, 'next').next == none { 'True' } else { 'False' }).str())
	println((if py2v_same1(queue.front, queue.back) { 'True' } else { 'False' }).str() + ' ' + (py2v_optional_text1(queue.front)).str())
	println((queue.get()).str() + ' ' + (if py2v_absent1(queue.front) { 'True' } else { 'False' }).str() + ' ' + (if py2v_absent1(queue.back) {
		'True'
	} else {
		'False'
	}).str() + ' ' + (if py2v_same1(queue.front, queue.back) { 'True' } else { 'False' }).str())
}

fn py2v_some1[T](value ?&T, attr string) &T {
	return value or {
		flush_stdout()
		eprintln("AttributeError: 'NoneType' object has no attribute '${attr}'")
		exit(1)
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

fn py2v_same1[T](a ?&T, b ?&T) bool {
	x := a or { return b == none }
	y := b or { return false }
	return voidptr(x) == voidptr(y)
}

fn main() {
	main_func()
}
