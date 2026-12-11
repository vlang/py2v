module main

pub struct Stack {
pub mut:
	items []int
}

fn (mut self Stack) init() {
	self.items = []int{}
}

fn (mut self Stack) push(item int) {
	self.items << item
}

fn (mut self Stack) pop() int {
	return self.items.pop()
}

pub fn py2v_new_stack() Stack {
	mut py2v_instance := Stack{}
	py2v_instance.init()
	return py2v_instance
}

fn drain(mut stack Stack) int {
	mut total := 0
	for stack.items.len > 0 {
		py2v_old1 := total
		py2v_aug_result2 := py2v_integer_add1(py2v_old1, stack.pop(), 'print_argument_order.py:15', 'addition')
		total = py2v_aug_result2
	}
	return total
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
	mut s := py2v_new_stack()
	for i in int(0) .. int(6) {
		s.push(i)
	}
	println([
		(py2v_integer_mul1(s.pop(), 10, 'print_argument_order.py:22', 'multiplication')).str(),
		(s.items).str(),
	].join(' '))
	println([
		(py2v_integer_mul1(s.pop(), 10, 'print_argument_order.py:23', 'multiplication')).str(),
		(s.items.len).str(),
	].join(', '))
	print([('top').str(),
		(py2v_integer_mul1(s.pop(), 3, 'print_argument_order.py:24', 'multiplication')).str(),
		('rest').str(), (s.items).str()].join(' ') + '.\n')
	println([
		(py2v_integer_mul1(drain(mut s), 2, 'print_argument_order.py:25', 'multiplication')).str(),
		(s.items).str(),
		(py2v_integer_mul1(s.items.len, 5, 'print_argument_order.py:25', 'multiplication')).str(),
	].join(' '))
	for i in int(0) .. int(4) {
		s.push(i)
	}
	text := ['top ' + (s.pop()).str() + ' rest ', (s.items).str()].join('')
	println(text)
	println([
		([
			'top ' + (py2v_integer_mul1(s.pop(), 2, 'print_argument_order.py:30', 'multiplication')).str() + ' rest ',
			(s.items).str(),
		].join('')).str(),
		(s.items).str(),
	].join(' '))
}
