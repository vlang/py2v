module main

pub struct Node {
pub mut:
	val  int
	next ?&Node
}

fn (mut self Node) init(val int) {
	self.val = val
	self.next = none
}

pub fn py2v_new_node(val int) &Node {
	mut py2v_instance := &Node{}
	py2v_instance.init(val)
	return py2v_instance
}

pub struct Stack {
pub mut:
	top ?&Node
}

fn (mut self Stack) init() {
	self.top = none
}

fn (mut self Stack) push(val int) {
	mut node := py2v_new_node(val)
	node.next = self.top
	self.top = node
}

fn (self Stack) peek() int {
	return py2v_some1(self.top, 'val').val
}

fn (mut self Stack) clear() {
	self.top = none
}

pub fn py2v_new_stack() Stack {
	mut py2v_instance := Stack{}
	py2v_instance.init()
	return py2v_instance
}

fn py2v_some1[T](value ?&T, attr string) &T {
	return value or {
		flush_stdout()
		eprintln("AttributeError: 'NoneType' object has no attribute '${attr}'")
		exit(1)
	}
}

fn main() {
	mut stack := py2v_new_stack()
	stack.push(1)
	stack.push(2)
	println([(stack.peek()).str(), (py2v_some1(py2v_some1(stack.top, 'next').next, 'val').val).str()].join(' '))
	stack.clear()
	println(if stack.top == none { 'True' } else { 'False' })
	println(stack.peek())
}
