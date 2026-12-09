module main

fn report() {
	mut quotient, mut remainder := split(17, 5)
	println('${quotient} ${remainder}')
	for step in int(0) .. int(3) {
		quotient, remainder = split(py2v_integer_add1(int(py2v_integer_add1(quotient, remainder, 'tuple_unpack_forward.py:8', 'addition')), step, 'tuple_unpack_forward.py:8', 'addition'), 2)
	}
	println('${quotient} ${remainder}')
	_, last := words()
	println(last)
}

fn split(x int, y int) (int, int) {
	return py2v_integer_floor_div1(x, y, 'tuple_unpack_forward.py:15'), py2v_integer_mod1(x, y, 'tuple_unpack_forward.py:15')
}

fn words() (string, string) {
	return 'left', 'right'
}

fn shadowed() {
	py2v_nested_736372697074_1_split := fn (x int, y int) []int {
		return [x, y]
	}
	py2v_unpack1 := py2v_nested_736372697074_1_split(4, 6)
	mut a := py2v_unpack1[0]
	mut b := py2v_unpack1[1]
	println('${a} ${b}')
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
fn py2v_integer_floor_div1(a int, b int, _ string) int {
	if b == 0 { panic('ZeroDivisionError: integer division or modulo by zero') }
	r := a % b
	adjust := r != 0 && (r < 0) != (b < 0)
	return a / b - int(adjust)
}

@[inline]
fn py2v_integer_mod1(a int, b int, _ string) int {
	if b == 0 { panic('ZeroDivisionError: integer modulo by zero') }
	if b == -1 { return 0 }
	r := a % b
	adjust := r != 0 && (r < 0) != (b < 0)
	return if adjust { r + b } else { r }
}

fn main() {
	report()
	shadowed()
}
