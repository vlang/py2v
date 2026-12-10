module main

import pyrt

type Any = pyrt.Value

pub struct Node {
pub mut:
	value          int
	next           Any
	py2v_identity1 []u8 = [u8(0)]
}

pub fn (a Node) py2v_equal1(b Node) bool {
	return a.py2v_identity1.data == b.py2v_identity1.data
}

pub fn (a Node) == (b Node) bool {
	return a.py2v_equal1(b)
}

fn (mut self Node) init(value int) {
	self.value = value
	self.next = none
}

pub struct Stack {
pub mut:
	top            Any
	py2v_identity1 []u8 = [u8(0)]
}

pub fn (a Stack) py2v_equal1(b Stack) bool {
	return a.py2v_identity1.data == b.py2v_identity1.data
}

pub fn (a Stack) == (b Stack) bool {
	return a.py2v_equal1(b)
}

fn (mut self Stack) init() {
	self.top = none
}

fn (mut self Stack) push(value int) {
	mut node := py2v_unsupported_init_node_unknown_field_type_next_1()
	node.next = self.top
	self.top = node
}

pub struct CountingStack {
	Stack
pub mut:
	count int
}

pub fn (a CountingStack) py2v_equal1(b CountingStack) bool {
	return a.Stack == b.Stack
}

pub fn (a CountingStack) == (b CountingStack) bool {
	return a.py2v_equal1(b)
}

fn (mut self CountingStack) init() {
	self.Stack.init()
	self.count = 0
}

fn (mut self CountingStack) push(value int) {
	self.Stack.push(value)
	self.count += 1
}

pub fn py2v_new_counting_stack() CountingStack {
	mut py2v_instance := CountingStack{}
	py2v_instance.init()
	return py2v_instance
}

pub struct Item {
pub mut:
	value          int
	link           Any
	py2v_identity1 []u8 = [u8(0)]
}

pub fn (a Item) py2v_equal1(b Item) bool {
	return a.py2v_identity1.data == b.py2v_identity1.data
}

pub fn (a Item) == (b Item) bool {
	return a.py2v_equal1(b)
}

fn (mut self Item) init(value int) {
	self.value = value
	self.link = none
}

pub struct Special {
	Item
pub mut:
	tag string
}

pub fn (a Special) py2v_equal1(b Special) bool {
	return a.Item == b.Item
}

pub fn (a Special) == (b Special) bool {
	return a.py2v_equal1(b)
}

fn (mut self Special) init(value int) {
	self.Item.init(value)
	self.tag = 'special'
}

pub fn py2v_new_special(value int) Special {
	mut py2v_instance := Special{}
	py2v_instance.init(value)
	return py2v_instance
}

fn main() {
	mut stack := py2v_new_counting_stack()
	stack.push(1)
	stack.push(2)
	println('${stack.top.value} ${stack.top.next.value} ${stack.count}')
	mut item := py2v_unsupported_init_item_unknown_field_type_link_2()
	item.link = py2v_unsupported_init_item_unknown_field_type_link_3()
	println(item.link.value)
	item.link = py2v_new_special(3)
	println('${item.link.value} ${item.link.tag}')
}
