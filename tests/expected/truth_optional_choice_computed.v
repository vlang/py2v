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

fn make(n int) &Node {
	println('make ${n}')
	mut node := py2v_new_node(n)
	if n > 1 {
		node.next = py2v_new_node(py2v_integer_mul1(n, 10, 'truth_optional_choice_computed.py:14', 'multiplication'))
	}
	return node
}

fn show(node ?&Node) string {
	return if node != none { (node.data).str() } else { '-' }
}

fn main_func() {
	spare := ?&Node(none)
	println(show(if make(1).next != none { make(1).next } else { spare }))
	println(show(if make(2).next != none { make(2).next } else { spare }))
	println(show(make(3).next && make(4).next))
}

@[noreturn]
fn py2v_integer_overflow1(site string, operation string) {
	flush_stdout()
	eprintln('py2v_integer_overflow: ${site}: ${operation} exceeds the V int range')
	exit(1)
}

@[inline]
fn py2v_integer_mul1(a int, b int, site string, operation string) int {
	max := int(9223372036854775807)
	min := -max - 1
	if (a > 0 && ((b > 0 && a > max / b) || b < min / a)) || (a < 0 && ((b > 0 && a < min / b) || (b < 0 && a < max / b))) {
		py2v_integer_overflow1(site, operation)
	}
	return a * b
}

fn main() {
	main_func()
}
