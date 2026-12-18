module main

pub struct Box {
pub mut:
	value int
}

fn (mut self Box) init(value int) {
	self.value = value
}

fn (self Box) copy() int {
	return self.value + 1
}

pub fn py2v_new_box(value int) Box {
	mut py2v_instance := Box{}
	py2v_instance.init(value)
	return py2v_instance
}

pub struct Tagger {
pub mut:
	name string
}

fn (mut self Tagger) init(name string) {
	self.name = name
}

fn (self Tagger) copy(tag string) string {
	return self.name + ':' + tag
}

fn (self Tagger) clear(n int) int {
	return py2v_integer_mul1(n, 2, 'container_copy_clear_reverse.py:17', 'multiplication')
}

fn (self Tagger) reverse(k int) int {
	return k - 1
}

pub fn py2v_new_tagger(name string) Tagger {
	mut py2v_instance := Tagger{}
	py2v_instance.init(name)
	return py2v_instance
}

fn main_func() {
	mut xs := [3, 1, 2]
	mut ys := xs.clone()
	ys << 9
	println('${xs} ${ys}')
	mut d := {
		'a': 1
		'b': 2
	}
	e := d.clone()
	d.clear()
	println('${d.len} ${e.len}')
	s := [1, 2]
	u := s.clone()
	println('${s.len} ${u.len}')
	xs.reverse_in_place()
	println(xs)
	xs.clear()
	println('${xs.len} ${ys.len}')
	b := py2v_new_box(4)
	println(b.copy())
	mut g := py2v_new_tagger('g')
	println(g.copy('x'))
	println(g.clear(5))
	println(g.reverse(7))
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
