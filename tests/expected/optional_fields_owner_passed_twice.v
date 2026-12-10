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
	top ?&Node
}

fn (mut self Stack) init() {
	self.top = none
}

pub fn py2v_new_stack() Stack {
	mut py2v_instance := Stack{}
	py2v_instance.init()
	return py2v_instance
}

fn show(stack Stack, mut other Stack) {
	other.top = py2v_new_node(7)
	println(stack.top.x)
}

fn main_func() {
	mut stack := py2v_new_stack()
	show(stack, mut stack)
}

fn main() {
	main_func()
}
