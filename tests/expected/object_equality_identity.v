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

pub struct Cell {
pub mut:
	data int
	next ?&Cell = none
}

fn find(head ?&Node, data int) ?&Node {
	mut node := ?&Node(none)
	node = head
	for node != none {
		if node.data == data {
			return node
		}
		node = node.next
	}
	return none
}

fn yes(flag bool) string {
	return if flag { 'yes' } else { 'no' }
}

fn main_func() {
	mut a := py2v_new_node(1)
	b := py2v_new_node(1)
	a.next = b
	println('${yes(py2v_same1(a, b))} ${yes(!py2v_same1(a, b))} ${yes(py2v_same1(a, a))}')
	println('${yes(py2v_same1(find(a, 1), a))} ${yes(find(a, 2) == none)} ${yes(py2v_same1(a.next, b))}')
	first := find(a, 1)
	again := find(a, 1)
	println('${yes(py2v_same1(first, again))} ${yes(!py2v_same1(first, b))} ${yes(first == none)}')
	c := &Cell{
		data: 1
	}
	d := &Cell{
		data: 1
	}
	println('${yes(c == d)} ${yes(c != d)}')
}

fn py2v_same1[T](a ?&T, b ?&T) bool {
	x := a or { return b == none }
	y := b or { return false }
	return voidptr(x) == voidptr(y)
}

fn main() {
	main_func()
}
