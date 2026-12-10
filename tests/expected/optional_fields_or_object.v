module main

pub struct Node {
pub mut:
	n    int
	next ?&Node
}

fn (mut self Node) init(n int) {
	self.n = n
	self.next = none
}

pub fn py2v_new_node(n int) &Node {
	mut py2v_instance := &Node{}
	py2v_instance.init(n)
	return py2v_instance
}

fn py2v_same1[T](a ?&T, b ?&T) bool {
	x := a or { return b == none }
	y := b or { return false }
	return voidptr(x) == voidptr(y)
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
	mut a := py2v_new_node(1)
	a.next = py2v_new_node(2)
	println((if py2v_same1(a.next, a.next) { 'True' } else { 'False' }).str() + ' ' + (if a.next != none {
		'True'
	} else {
		'False'
	}).str())
	println((if a.next != none { a.next } else { py2v_new_node(4) }).n)
	println(py2v_optional_default_object_text1(if a.next != none {
		a.next
	} else {
		py2v_new_node(4)
	}))
}
