module main

pub struct Node {
pub mut:
	x    int
	next ?&Node
}

fn (mut self Node) init(x int) {
	self.x = x
	self.next = none
}

pub fn py2v_new_node(x int) &Node {
	mut py2v_instance := &Node{}
	py2v_instance.init(x)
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

fn (mut self Stack) push(x int) {
	mut node := py2v_new_node(x)
	node.next = self.top
	self.top = node
	self.size += 1
}

fn (mut self Stack) pop() int {
	x := py2v_some1(self.top, 'x').x
	self.top = py2v_some1(self.top, 'next').next
	self.size -= 1
	return x
}

fn (self Stack) peek() int {
	return py2v_some1(self.top, 'x').x
}

pub fn py2v_new_stack() Stack {
	mut py2v_instance := Stack{}
	py2v_instance.init()
	return py2v_instance
}

fn fill(mut stack Stack, upto int) {
	py2v_range_stop1 := int(upto)
	for x in int(0) .. py2v_range_stop1 {
		stack.push(x)
	}
}

fn total(stack Stack) int {
	mut result := 0
	mut node := ?&Node(none)
	node = stack.top
	for node != none {
		py2v_old2 := result
		py2v_aug_result3 := py2v_integer_add1(py2v_old2, node.x, 'optional_fields_owner.py:37', 'addition')
		result = py2v_aug_result3
		node = node.next
	}
	return result
}

fn build(upto int) Stack {
	mut stack := py2v_new_stack()
	fill(mut stack, upto)
	return stack
}

fn main_func() {
	mut first := py2v_new_stack()
	fill(mut first, 3)
	first.push(10)
	println('${first.size} ${first.peek()} ${total(first)}')
	mut second := build(4)
	println('${second.size} ${second.pop()} ${second.peek()} ${total(second)}')
	println('${first.size} ${first.pop()} ${first.pop()} ${total(first)}')
	println([(build(2).peek()).str(), (py2v_some1(py2v_some1(first.top, 'next').next, 'x').x).str(),
		(if py2v_absent1(py2v_some1(py2v_some1(first.top, 'next').next, 'next').next) {
			'True'
		} else {
			'False'
		}).str()].join(' '))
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

fn main() {
	main_func()
}
