module main

import math

pub struct Tally {
pub mut:
	count int
}

fn (mut self Tally) init() {
	self.count = 0
}

fn (mut self Tally) text(value string) string {
	self.count += 1
	return value
}

fn (mut self Tally) width(value int) int {
	self.count += 1
	return value
}

pub fn py2v_new_tally() Tally {
	mut py2v_instance := Tally{}
	py2v_instance.init()
	return py2v_instance
}

pub struct Label {
pub mut:
	name string
}

fn (mut self Label) init(name string) {
	self.name = name
}

fn (self Label) ljust(width int) string {
	return '<' + self.name + width.str()
}

fn (self Label) rjust(width int, fill string) string {
	return fill + self.name + '>' + width.str()
}

fn (self Label) center(width int) string {
	return '|' + self.name + '|' + width.str()
}

pub fn py2v_new_label(name string) Label {
	mut py2v_instance := Label{}
	py2v_instance.init(name)
	return py2v_instance
}

fn pad(text string) {
	println('[' + py2v_string_center1(text, 6, ' ', -1) + ']')
	println('[' + py2v_string_center1(text, 6, '·', 1) + ']')
	println('[' + py2v_string_center1(text, 7, '·', 0) + ']')
	println('[' + py2v_string_center1(text, 2, ' ', 0) + ']')
}

fn py2v_string_center1(value string, width int, fill string, side int) string {
	if fill.runes().len != 1 {
		panic('TypeError: The fill character must be exactly one character long')
	}
	length := value.runes().len
	if width <= length {
		return value
	}
	padding := width - length
	left := match side {
		-1 { 0 }
		1 { padding }
		else { padding / 2 + (padding & width & 1) }
	}
	return fill.repeat(left) + value + fill.repeat(padding - left)
}

fn main() {
	mut tally := py2v_new_tally()
	println('[' + py2v_string_center1(tally.text('ab'), tally.width(5), tally.text('*'), -1) + ']')
	println('[' + py2v_string_center1(tally.text('ab'), tally.width(5), tally.text('-'), 1) + ']')
	println('[' + py2v_string_center1(tally.text('ab'), tally.width(6), tally.text('='), 0) + ']')
	println(tally.count)
	pad('café')
	pad('hi')
	label := py2v_new_label('x')
	println(label.ljust(3))
	println(label.rjust(4, '#'))
	println(label.center(5))
	println(int(math.floor(f64(2.5))))
}
