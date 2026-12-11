module main

pub struct Counter {
pub mut:
	value ?int
}

fn (mut self Counter) init(start ?int) {
	self.value = start
}

fn (self Counter) get() ?int {
	return self.value
}

fn (mut self Counter) take() ?int {
	value := self.value
	if value != none {
		self.value = if value > 0 { value - 1 } else { none }
	}
	return value
}

pub fn py2v_new_counter(start ?int) Counter {
	mut py2v_instance := Counter{}
	py2v_instance.init(start)
	return py2v_instance
}

fn number(n int) ?int {
	println('number ${n}')
	return if n < 0 { none } else { n }
}

fn ratio(n int) ?f64 {
	return if n < 0 { none } else { f64(n) / 2 }
}

fn flag(n int) ?bool {
	return if n < 0 { none } else { n > 0 }
}

fn word(n int) ?string {
	return if n < 0 { none } else { 'ab'.repeat(n) }
}

fn items(n int) ?[]int {
	return if n < 0 { none } else { py2v_range_array1(0, py2v_range_bound1(n), 1) }
}

fn table(n int) ?map[string]int {
	if n < 0 {
		return none
	}
	mut out := map[string]int{}
	py2v_range_stop1 := int(n)
	for i in int(0) .. py2v_range_stop1 {
		out[i.str()] = i
	}
	return out
}

fn describe(n int) string {
	mut parts := []string{}
	if (number(n) or { 0 }) != 0 {
		parts << 'int'
	}
	if !((ratio(n) or { 0.0 }) != 0.0) {
		parts << 'no-float'
	}
	parts << if flag(n) or { false } { 'bool' } else { 'no-bool' }
	if (word(n) or { '' }) != '' && (items(n) or { []int{} }).len > 0 {
		parts << 'str+list'
	}
	if (table(n) or { map[string]int{} }).len > 0 || (flag(n) or { false }) {
		parts << 'dict|bool'
	}
	return parts.join(' ')
}

fn main_func() {
	for n in [-1, 0, 2] {
		println('${n} ${describe(n)}')
	}
	println('${py2v_range_array1(py2v_range_bound1(-1), py2v_range_bound1(3), 1).filter((items(it) or { []int{} }).len > 0).map(it)} ${py2v_range_array1(py2v_range_bound1(-1), py2v_range_bound1(3), 1).filter(!((table(it) or { map[string]int{} }).len > 0)).map(it)}')
	mut counter := py2v_new_counter(2)
	mut steps := 0
	for (counter.take() or { 0 }) != 0 {
		steps = py2v_integer_add1(steps, 1, 'truth_optional_call_values.py:69', 'addition')
	}
	left := counter.get()
	println('${steps} ${if left == none { 'none' } else { 'some' }} ${if (py2v_new_counter(0).get() or { 0 }) != 0 {
		'set'
	} else {
		'unset'
	}}')
	assert (py2v_new_counter(3).get() or { 0 }) != 0
	if (py2v_new_counter(5).get() or { 0 }) != 0 {
		if (number(1) or { 0 }) != 0 {
			println('nested')
		}
	}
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
fn py2v_integer_add1(a int, b int, site string, operation string) int {
	max := int(9223372036854775807)
	min := -max - 1
	if (b > 0 && a > max - b) || (b < 0 && a < min - b) { py2v_integer_overflow1(site, operation) }
	return a + b
}

fn main() {
	main_func()
}
