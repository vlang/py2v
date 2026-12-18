module main

pub struct Shelf {
pub mut:
	name string
}

fn (mut self Shelf) init(name string) {
	self.name = name
}

fn (self Shelf) keys(tag string) string {
	return self.name + ':' + tag
}

fn (self Shelf) values(n int) []int {
	return py2v_range_array1(0, py2v_range_bound1(n), 1).map(py2v_integer_mul1(it, 2, 'dict_views_guard.py:13', 'multiplication'))
}

fn (self Shelf) items(a int, b int) int {
	return int(py2v_integer_mul1(a, 10, 'dict_views_guard.py:16', 'multiplication')) + b
}

pub fn py2v_new_shelf(name string) Shelf {
	mut py2v_instance := Shelf{}
	py2v_instance.init(name)
	return py2v_instance
}

fn main_func() {
	d := map[string]int{
		'a': 1
		'b': 2
		'c': 3
	}
	println(d.keys().clone())
	println(d.values().clone())
	for k, v_ in d {
		println('${k} ${v_}')
	}
	mut total := 0
	for v_ in d.values() {
		total = py2v_integer_add1(total, v_, 'dict_views_guard.py:27', 'addition')
	}
	println(total)
	shelf := py2v_new_shelf('s')
	println(shelf.keys('x'))
	println(shelf.values(3))
	println(shelf.items(4, 2))
}

@[inline]
fn py2v_range_bound1[T](value T) int {
	$if T is $int || T is bool {
		return int(value)
	} $else $if T is $sumtype {
		$for variant in T.variants {
			$if variant is $int || variant is bool {
				if value is variant {
					return int(value)
				}
			}
		}
		panic('TypeError: range needs integer bounds')
	} $else {
		$compile_error('py2v_unsupported_range_bound: range needs integer bounds')
	}
}

fn py2v_range_array1(start int, stop int, step int) []int {
	if step == 0 {
		panic('ValueError: range() arg 3 must not be zero')
	}
	mut values := []int{}
	for current := start; if step > 0 { current < stop } else { current > stop }; current += step {
		values << current
		if step > 0 {
			if u64(step) >= u64(stop) - u64(current) { break }
		} else if u64(0) - u64(step) >= u64(current) - u64(stop) {
			break
		}
	}
	return values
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
