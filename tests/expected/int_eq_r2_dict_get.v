module main

pub struct Store {
}

fn (self Store) load() map[string]int {
	return {
		'a': 1
		'b': 2
	}
}

fn (self Store) pick(key string) int {
	return self.load()[key] or { 0 }
}

fn (self Store) total() int {
	mut n := 0
	for k, v_ in self.load() {
		n = py2v_integer_add1(n, v_, 'int_eq_r2_dict_get.py:11', 'addition')
	}
	return n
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
	s := Store{}
	println((s.pick('a')).str() + ' ' + (s.pick('z')).str() + ' ' + (s.total()).str())
}
