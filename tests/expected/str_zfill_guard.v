module main

import math

pub struct Badge {
pub mut:
	label string
}

fn (mut self Badge) init(label string) {
	self.label = label
}

fn (self Badge) zfill(width int) string {
	return '[' + self.label + ':' + width.str() + ']'
}

pub fn py2v_new_badge(label string) Badge {
	mut py2v_instance := Badge{}
	py2v_instance.init(label)
	return py2v_instance
}

pub struct Grid {
pub mut:
	rows int
}

fn (mut self Grid) init(rows int) {
	self.rows = rows
}

fn (self Grid) zfill(a int, b int) int {
	return int(py2v_integer_mul1(self.rows, a, 'str_zfill_guard.py:19', 'multiplication')) + b
}

pub fn py2v_new_grid(rows int) Grid {
	mut py2v_instance := Grid{}
	py2v_instance.init(rows)
	return py2v_instance
}

fn pad(text string, width int) string {
	return py2v_zfill1(text, width)
}

fn main_func() {
	println(py2v_zfill1('42', 5))
	println(py2v_zfill1('-42', 5))
	println(py2v_zfill1('+42', 5))
	println(py2v_zfill1('-', 3))
	println(py2v_zfill1('', 3))
	println(py2v_zfill1('café', 6))
	println(py2v_zfill1('42', -2))
	width := int(math.floor(f64('abcd'.len_utf8() * 1.5)))
	for text in ['7', '-7', '+7', '', '-', 'café', '123456789'] {
		println('${pad(text, width)} ${pad(text, -2)} ${py2v_zfill1(text, width)}')
	}
	badge := py2v_new_badge('id')
	println(badge.zfill(4))
	grid := py2v_new_grid(3)
	println(grid.zfill(2, 5))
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

fn py2v_zfill1(text string, width int) string {
	length := text.len_utf8()
	if width <= length { return text }
	zeros := '0'.repeat(width - length)
	if text.len > 0 && (text[0] == `+` || text[0] == `-`) {
		return text[..1] + zeros + text[1..]
	}
	return zeros + text
}

fn main() {
	main_func()
}
