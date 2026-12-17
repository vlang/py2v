module main

pub struct Stack {
pub mut:
	items []int
}

fn (mut self Stack) init() {
	self.items = [int(1), 2, 3]
}

fn (mut self Stack) push_under_top(value int) {
	py2v_list_insert1[int](mut self.items, -1, value)
}

pub fn py2v_new_stack() Stack {
	mut py2v_instance := Stack{}
	py2v_instance.init()
	return py2v_instance
}

pub struct Tree {
pub mut:
	log []int
}

fn (mut self Tree) init() {
	self.log = []int{}
}

fn (mut self Tree) insert(a int, b int, c int) {
	self.log << int(a + b) + c
}

pub fn py2v_new_tree() Tree {
	mut py2v_instance := Tree{}
	py2v_instance.init()
	return py2v_instance
}

pub struct Bag {
pub mut:
	total int
}

fn (mut self Bag) init() {
	self.total = 0
}

fn (mut self Bag) insert(x int) {
	self.total += x
}

pub fn py2v_new_bag() Bag {
	mut py2v_instance := Bag{}
	py2v_instance.init()
	return py2v_instance
}

fn insert_at(mut xs []int, index int, value int) {
	py2v_list_insert1[int](mut xs, index, value)
}

fn main_func() {
	mut xs := [1, 2, 3]
	xs.insert(0, 10)
	println(xs)
	py2v_list_insert1[int](mut xs, -1, 20)
	println(xs)
	py2v_list_insert1[int](mut xs, -100, 30)
	println(xs)
	py2v_list_insert1[int](mut xs, 100, 40)
	println(xs)
	py2v_list_insert1[int](mut xs, 2, 50)
	println(xs)
	py2v_list_insert1[int](mut xs, xs.len, 60)
	println(xs)
	insert_at(mut xs, -2, 70)
	println(xs)
	mut empty := []int{}
	py2v_list_insert1[int](mut empty, -1, 5)
	py2v_list_insert1[int](mut empty, 3, 6)
	py2v_list_insert1[int](mut empty, -7, 4)
	println(empty)
	py2v_range_start1 := int(-4)
	py2v_range_stop2 := int(5)
	for i in py2v_range_start1 .. py2v_range_stop2 {
		mut ys := [1, 2]
		py2v_list_insert1[int](mut ys, i, 9)
		println('${i} ${ys}')
	}
	mut words := ['b']
	py2v_list_insert1[string](mut words, -5, 'a')
	py2v_list_insert1[string](mut words, 9, 'c')
	println(words)
	mut floats := [1.5]
	py2v_list_insert1[f64](mut floats, -1, 0.5)
	py2v_list_insert1[f64](mut floats, 5, 2.5)
	println(floats)
	mut s := py2v_new_stack()
	s.push_under_top(99)
	s.push_under_top(98)
	println(s.items)
	mut t := py2v_new_tree()
	t.insert(1, 2, 3)
	t.insert(4, 5, 6)
	println(t.log)
	mut b := py2v_new_bag()
	b.insert(5)
	b.insert(7)
	println(b.total)
}

fn py2v_list_insert1[T](mut items []T, index int, value T) {
	mut position := if index < 0 { items.len + index } else { index }
	if position < 0 {
		position = 0
	} else if position > items.len {
		position = items.len
	}
	items.insert(position, value)
}

fn main() {
	main_func()
}
