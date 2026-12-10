module main

import arrays

fn stamp(tag string) []int {
	println(tag)
	return [tag.len_utf8()]
}

fn item(tag string) int {
	println(tag)
	return py2v_integer_mul1(tag.len_utf8(), 10, 'list_concat_order.py:8', 'multiplication')
}

fn rows(tag string) [][]int {
	println(tag)
	return [[tag.len_utf8()]]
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
	println(arrays.flatten[int]([stamp('a'), [item('bb')]]))
	println(arrays.flatten[int]([stamp('a'), []int{len: 2, init: index}.map(item('bb'))]))
	println(arrays.flatten[int]([stamp('a'), [item('bb')].repeat(2)]))
	println(arrays.flatten[int]([arrays.flatten[int]([[item('a')], stamp('bb')]), [item('ccc')]]))
	println(arrays.flatten[[]int]([rows('a'), [stamp('bb')]]))
	values := [1, 2]
	println(arrays.append[int](values, [item('e')]).str() + ' ' + arrays.append[int]([item('f')], values).str() + ' ' + arrays.append[int](stamp('g'), values[1..]).str())
	mut total := arrays.flatten[int]([stamp('h'), stamp('ii')])
	total << [item('jjj')]
	println('${total} ${arrays.append[int]([total.len], total[..1])}')
}
