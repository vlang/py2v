module main

import math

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

pub struct Chain {
pub mut:
	head ?&Node
}

fn (mut self Chain) init() {
	self.head = none
}

fn (mut self Chain) push(data int) {
	mut node := py2v_new_node(data)
	node.next = self.head
	self.head = node
}

fn (self Chain) locate(data int) ?&Node {
	mut node := ?&Node(none)
	node = self.head
	for node != none {
		if node.data == data {
			return node
		}
		node = node.next
	}
	return none
}

fn (self Chain) first() int {
	return if self.head != none { self.head.data } else { -1 }
}

fn (self Chain) second() int {
	if self.head != none && py2v_some1(self.head, 'next').next != none {
		return py2v_some1(py2v_some1(self.head, 'next').next, 'data').data
	}
	return -1
}

fn (self Chain) contains(data int) bool {
	if self.locate(data) != none {
		return true
	}
	return false
}

pub fn py2v_new_chain() Chain {
	mut py2v_instance := Chain{}
	py2v_instance.init()
	return py2v_instance
}

fn yes(flag bool) string {
	return if flag { 'yes' } else { 'no' }
}

fn total(head ?&Node) int {
	mut s := 0
	mut node := ?&Node(none)
	node = head
	for node != none {
		py2v_old1 := s
		py2v_aug_result2 := py2v_integer_add1(py2v_old1, node.data, 'truth_optional_object_forms.py:49', 'addition')
		s = py2v_aug_result2
		node = node.next
	}
	return s
}

fn last(py2v_head_in3 ?&Node) int {
	mut head := py2v_head_in3
	if !(head != none) {
		return -1
	}
	for py2v_some1(head, 'next').next != none {
		head = py2v_some1(head, 'next').next
	}
	return py2v_some1(head, 'data').data
}

fn both(a ?&Node, b ?&Node) string {
	if a != none {
		if b != none {
			return 'both'
		}
		return 'first'
	}
	return if b != none { 'second' } else { 'neither' }
}

fn checked(head ?&Node) int {
	assert head != none
	return py2v_some1(head, 'data').data
}

fn evens(head ?&Node) []int {
	mut out := []int{}
	mut node := ?&Node(none)
	node = head
	for node != none && py2v_some1(node, 'data').data < 9 {
		if math.modulo_floored[int](py2v_some1(node, 'data').data, 2) == 0 {
			out << py2v_some1(node, 'data').data
		}
		node = py2v_some1(node, 'next').next
	}
	return out
}

fn main_func() {
	mut chain := py2v_new_chain()
	println('${chain.first()} ${chain.second()} ${yes(chain.contains(1))}')
	println('${total(chain.head)} ${last(chain.head)}')
	for i in int(1) .. int(6) {
		chain.push(i)
	}
	println('${chain.first()} ${chain.second()} ${yes(chain.contains(3))} ${yes(chain.contains(7))}')
	println('${total(chain.head)} ${last(chain.head)} ${evens(chain.head)} ${checked(chain.head)}')
	found := chain.locate(4)
	println('${if found != none { found.data } else { -1 }} ${yes(!(chain.locate(8) != none))} ${yes(!!(chain.locate(2) != none))}')
	println('${both(chain.head, none)} ${both(none, chain.head)}')
	println('${both(chain.head, found)} ${both(none, none)}')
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

fn main() {
	main_func()
}
