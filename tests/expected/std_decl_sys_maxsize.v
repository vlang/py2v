module main

import os

fn within_limits(nums []int) int {
	mut count := 0
	for n in nums {
		if n < i64(9223372036854775807) && n > int(-9223372036854775808) {
			count = py2v_integer_add1(count, 1, 'std_decl_sys_maxsize.py:8', 'addition')
		}
	}
	return count
}

fn main_func() {
	println((within_limits([3, 1, 2])).str() + ' ' + (if 5 == i64(9223372036854775807) {
		'True'
	} else {
		'False'
	}).str() + ' ' + (if i64(9223372036854775807) > i64(4611686018427387904) {
		'True'
	} else {
		'False'
	}).str())
	println((if int(9223372036854775806) > 0 { 'True' } else { 'False' }).str() + ' ' + (if -i64(9223372036854775807) < 0 {
		'True'
	} else {
		'False'
	}).str() + ' ' + (if i64(9223372036854775806) == int(9223372036854775806) {
		'True'
	} else {
		'False'
	}).str())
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
