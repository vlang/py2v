module main

import pyrt
import arrays

fn grow(py2v_items_in1 &pyrt.ListRef[int]) {
	mut items := unsafe { py2v_items_in1 }
	items.items << items.items.len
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
	mut first := [1, 2]
	mut second := [3]
	mut joined := arrays.append[int](arrays.append[int](first[..1], second), first[1..])
	joined[0] = 10
	joined << 20
	println('${first} ${second} ${joined}')
	first << 4
	second[0] = 30
	println('${first} ${second} ${joined}')
	mut twice := arrays.append[int](first.map(it), first)
	twice[0] = -1
	println('${first} ${twice}')
	mut total := pyrt.list_ref[int]([5])
	alias := total
	mut py2v_old2 := total
	py2v_old2.items << arrays.flatten[int]([
		pyrt.list_ref_slice[int](total, 0, 1, false, true),
		total.items.map(py2v_integer_mul1(it, 2, 'list_concat_fresh.py:20', 'multiplication')),
	])
	total = py2v_old2
	println('${total.items.str()} ${alias.items.str()}')
	total = pyrt.list_ref[int](arrays.append[int](pyrt.list_ref_slice[int](total, 1, 0, true, false), [7]))
	println('${total.items.str()} ${alias.items.str()}')
	owner := pyrt.list_ref[int]([0])
	mut same := owner
	grow(same)
	mut merged := pyrt.list_ref[int](arrays.flatten[int]([owner.items.map(it), owner.items]))
	grow(merged)
	println('${owner.items.str()} ${same.items.str()} ${merged.items.str()}')
	rows := pyrt.list_ref[&pyrt.ListRef[int]]([pyrt.list_ref[int]([1]), pyrt.list_ref[int]([2])])
	mut copied := pyrt.list_ref[&pyrt.ListRef[int]](arrays.flatten[&pyrt.ListRef[int]]([
		pyrt.list_ref[&pyrt.ListRef[int]](pyrt.list_ref_slice[&pyrt.ListRef[int]](rows, 0, 1, false, true)).items,
		pyrt.list_ref[&pyrt.ListRef[int]](pyrt.list_ref_slice[&pyrt.ListRef[int]](rows, 1, 0, true, false)).items,
	]))
	copied.items[0].items << 9
	copied.items << pyrt.list_ref[int]([3])
	println('${pyrt.str(pyrt.box(rows))} ${pyrt.str(pyrt.box(copied))}')
}
