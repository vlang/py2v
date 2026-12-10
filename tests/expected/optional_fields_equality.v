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

fn (self &Node) same_as(other &Node) bool {
	return py2v_same1(self, other)
}

fn (self &Node) follows(other &Node) bool {
	return py2v_same1(other.next, self)
}

pub fn py2v_new_node(value int) &Node {
	mut py2v_instance := &Node{}
	py2v_instance.init(value)
	return py2v_instance
}

pub struct Item {
pub mut:
	value int
	next  ?&Item = none
}

fn main_func() {
	mut first := py2v_new_node(5)
	mut second := py2v_new_node(5)
	println((if py2v_same1(first.next, second.next) { 'True' } else { 'False' }).str() + ' ' + (if !py2v_same1(first.next, second.next) {
		'True'
	} else {
		'False'
	}).str())
	first.next = py2v_new_node(7)
	second.next = py2v_new_node(7)
	println((if py2v_same1(first.next, second.next) { 'True' } else { 'False' }).str() + ' ' + (if !py2v_same1(first.next, second.next) {
		'True'
	} else {
		'False'
	}).str() + ' ' + (if py2v_same1(first.next, second.next) { 'True' } else { 'False' }).str())
	second.next = first.next
	println((if py2v_same1(first.next, second.next) { 'True' } else { 'False' }).str() + ' ' + (if !py2v_same1(first.next, second.next) {
		'True'
	} else {
		'False'
	}).str() + ' ' + (if py2v_same1(first.next, second.next) { 'True' } else { 'False' }).str())
	println((if py2v_same1(first.next, second) { 'True' } else { 'False' }).str() + ' ' + (if py2v_same1(second, first.next) {
		'True'
	} else {
		'False'
	}).str() + ' ' + (if py2v_same1(first, second) { 'True' } else { 'False' }).str() + ' ' + (if py2v_same1(first, first) {
		'True'
	} else {
		'False'
	}).str())
	println((if py2v_same1(py2v_some1(first.next, 'next').next, py2v_some1(second.next, 'next').next) {
		'True'
	} else {
		'False'
	}).str() + ' ' + (if py2v_some1(first.next, 'next').next == none { 'True' } else { 'False' }).str() + ' ' + (if first.next != none {
		'True'
	} else {
		'False'
	}).str())
	nodes := [first, second, first]
	println((if py2v_same1(nodes[0], nodes[1]) { 'True' } else { 'False' }).str() + ' ' + (if py2v_same1(nodes[0], nodes[2]) {
		'True'
	} else {
		'False'
	}).str() + ' ' + (if !py2v_same1(nodes[0], nodes[1]) { 'True' } else { 'False' }).str())
	same := nodes.map(py2v_same1(it, first))
	other := nodes.map(!py2v_same1(it, second))
	println((if same[0] { 'True' } else { 'False' }).str() + ' ' + (if same[1] {
		'True'
	} else {
		'False'
	}).str() + ' ' + (if same[2] { 'True' } else { 'False' }).str() + ' ' + (if other[0] {
		'True'
	} else {
		'False'
	}).str() + ' ' + (if other[1] { 'True' } else { 'False' }).str())
	for node in nodes {
		print((if py2v_same1(node, second) { 'True' } else { 'False' }).str() + ' ' + (if !py2v_same1(node, first) {
			'True'
		} else {
			'False'
		}).str() + ' ')
	}
	println('')
	println((if first.same_as(second) { 'True' } else { 'False' }).str() + ' ' + (if first.same_as(nodes[2]) {
		'True'
	} else {
		'False'
	}).str() + ' ' + (if py2v_some1(first.next, 'follows').follows(second) {
		'True'
	} else {
		'False'
	}).str())
	println((if &Item{
		value: 1
	} == &Item{
		value: 1
	} {
		'True'
	} else {
		'False'
	}).str() + ' ' + (if &Item{
		value: 1
		next:  &Item{
			value: 2
		}
	} == &Item{
		value: 1
		next:  &Item{
			value: 3
		}
	} {
		'True'
	} else {
		'False'
	}).str())
}

fn py2v_same1[T](a ?&T, b ?&T) bool {
	x := a or { return b == none }
	y := b or { return false }
	return voidptr(x) == voidptr(y)
}

fn py2v_some1[T](value ?&T, attr string) &T {
	return value or {
		flush_stdout()
		eprintln("AttributeError: 'NoneType' object has no attribute '${attr}'")
		exit(1)
	}
}

fn main() {
	main_func()
}
