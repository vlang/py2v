module main

import pyrt

type Any = pyrt.Value

pub struct Board {
pub mut:
	cells   []bool
	rows    [][]bool
	seen    []bool
	pending []bool
}

fn (self Board) show() string {
	return 'cells ' + py2v_container_text1(self.cells) + ' pending ${py2v_container_text1(self.pending)}'
}

pub struct Labeled {
	Board
pub mut:
	name string = ''
}

pub struct Base {
pub mut:
	flags []bool
}

fn (mut self Base) init() {
	self.flags = [true, false]
}

pub fn py2v_new_base() Base {
	mut py2v_instance := Base{}
	py2v_instance.init()
	return py2v_instance
}

pub struct Renamed {
	Base
pub mut:
	flags string
}

fn (mut self Renamed) init() {
	self.flags = 'word'
}

pub fn py2v_new_renamed() Renamed {
	mut py2v_instance := Renamed{}
	py2v_instance.init()
	return py2v_instance
}

pub struct Retyped {
	Base
pub mut:
	flags string
}

fn (mut self Retyped) init() {
	self.flags = 'text'
}

pub fn py2v_new_retyped() Retyped {
	mut py2v_instance := Retyped{}
	py2v_instance.init()
	return py2v_instance
}

pub struct Pair {
pub mut:
	both []Any
	one  []Any
}

pub fn (a Pair) py2v_equal1(b Pair) bool {
	return pyrt.eq(pyrt.box(a.both), pyrt.box(b.both)) && pyrt.eq(pyrt.box(a.one), pyrt.box(b.one))
}

pub fn (a Pair) == (b Pair) bool {
	return a.py2v_equal1(b)
}

pub struct Probe {
pub mut:
	hits  []bool
	count int
}

fn main_func() {
	board := Board{
		cells:   [true, false]
		rows:    [[false], [true, true]]
		seen:    [3 > 2]
		pending: [1 > 2]
	}
	println('${py2v_container_text1(board.cells)} ${py2v_container_text1(board.rows)} ${py2v_bool_set_text1(board.seen)}')
	println((py2v_container_text1(board.rows)).str() + ' ' + ('${py2v_bool_set_text1(board.seen)}').str() + ' ' + ('${py2v_container_text1(board.pending)}').str())
	println(board.show())
	labeled := Labeled{
		name:  'x'
		Board: Board{ cells: [1, 2].map(it > 1), rows: [], seen: [], pending: [] }
	}
	println((py2v_container_text1(labeled.cells)).str() + ' ' + ('${py2v_bool_set_text1(labeled.seen)}').str() + ' ' + (labeled.name).str())
	probe := Probe{
		hits:  [false]
		count: 1
	}
	println((py2v_container_text1(probe.hits)).str() + ' ' + ('${py2v_container_text1(probe.hits)}').str())
	println(((py2v_new_renamed().flags).str()).str() + ' ' + ('${py2v_new_retyped().flags}').str() + ' ' + (pyrt.str(pyrt.box(py2v_new_base().flags))).str())
	pair := Pair{
		both: [true, false]
		one:  [probe.count > 5]
	}
	println((py2v_runtime_tuple_text1(pair.both)).str() + ' ' + (py2v_runtime_tuple_text1(pair.one)).str() + ' ' + ('${py2v_runtime_tuple_text1(pair.both)}').str())
}

fn py2v_container_text1[T](value T) string {
	$if T is bool {
		return if value { 'True' } else { 'False' }
	} $else $if T is int || T is i64 || T is u64 {
		return value.str()
	} $else $if T is string {
		return py2v_quoted_text1(value)
	} $else $if T is $array {
		mut items := []string{cap: value.len}
		for item in value {
			items << py2v_container_text1(item)
		}
		return '[' + items.join(', ') + ']'
	} $else $if T is $map {
		mut items := []string{cap: value.len}
		for key, item in value {
			items << py2v_container_text1(key) + ': ' + py2v_container_text1(item)
		}
		return '{' + items.join(', ') + '}'
	} $else {
		$compile_error('py2v_unsupported_container_text: Python text of a list or dict needs bool, int or str items')
	}
}

fn py2v_bool_set_text1(values []bool) string {
	items := [false, true].filter(it in values).map(if it { 'True' } else { 'False' })
	return if items.len == 0 { 'set()' } else { '{' + items.join(', ') + '}' }
}

fn py2v_runtime_tuple_text1[T](values []T) string {
	mut items := []string{cap: values.len}
	for item in values {
		items << pyrt.repr(pyrt.box(item))
	}
	trailing := if items.len == 1 { ',' } else { '' }
	return '(' + items.join(', ') + trailing + ')'
}

fn main() {
	main_func()
}
