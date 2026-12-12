module main

import pyrt

type Any = pyrt.Value

fn py2v_map_key1[K, V](m map[K]V, key K) K {
	if key !in m { pyrt.fail(pyrt.key_error(pyrt.box(key))) }
	return key
}

fn py2v_list_pop1[T](mut items []T, index int) T {
	position := if index < 0 { items.len + index } else { index }
	if position < 0 || position >= items.len {
		message := if items.len == 0 { 'pop from empty list' } else { 'pop index out of range' }
		flush_stdout()
		eprintln('IndexError: ' + message)
		exit(1)
	}
	value := items[position]
	items.delete(position)
	return value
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

fn py2v_integer_sum1[T](items []T, start int, site string) int {
	$if (T is $int && T !is u64) || T is bool {
		mut total := start
		for item in items { total = py2v_integer_add1(total, int(item), site, 'sum') }
		return total
	} $else {
		$compile_error('py2v_unsupported_integer_sum: expected native integer elements')
	}
}

fn main() {
	d1 := {
		'a': pyrt.list_ref[int]([1, 2])
	}
	mut a1 := d1[py2v_map_key1(d1, 'a')]
	println((py2v_list_pop1[int](mut a1.items, 0)).str())
	d2 := {
		'a': pyrt.list_ref[int]([1, 2])
	}
	mut a2 := d2[py2v_map_key1(d2, 'a')]
	println((py2v_list_pop1[int](mut a2.items, 0)).str() + ' ' + (if true {
		'True'
	} else {
		'False'
	}).str())
	d3 := {
		'a': pyrt.list_ref[int]([1, 2])
	}
	mut a3 := d3[py2v_map_key1(d3, 'a')]
	println([(py2v_list_pop1[int](mut a3.items, 0)).str(),
		(if 1 == 1 { 'True' } else { 'False' }).str()].join(' '))
	d4 := {
		'a': pyrt.list_ref[int]([1, 2])
	}
	mut a4 := d4[py2v_map_key1(d4, 'a')]
	println([(py2v_list_pop1[int](mut a4.items, 0)).str(),
		((d4['b'] or { pyrt.list_ref[int]([]int{}) }).items.str()).str()].join(' '))
	d5 := {
		'a': pyrt.list_ref[int]([1, 2])
	}
	mut a5 := d5[py2v_map_key1(d5, 'a')]
	println(py2v_integer_sum1([py2v_list_pop1[int](mut a5.items, 0), 99], 0, 'list_pop_index_regressions.py:19'))
	d6 := {
		'a': pyrt.list_ref[int]([1, 2])
	}
	mut a6 := d6[py2v_map_key1(d6, 'a')]
	println((d6[py2v_map_key1(d6, 'a')].items[0]).str() + ' ' + (py2v_list_pop1[int](mut a6.items, 0)).str())
	d7 := {
		'a': pyrt.list_ref[int]([1, 2])
	}
	mut a7 := d7[py2v_map_key1(d7, 'a')]
	println([(py2v_list_pop1[int](mut a7.items, 0)).str(), (map[string]Any{
		'a': 1
	}.len).str()].join(' '))
	d8 := {
		'a': pyrt.list_ref[int]([1, 2])
	}
	mut a8 := d8[py2v_map_key1(d8, 'a')]
	println('ok:' + (py2v_list_pop1[int](mut a8.items, 0)).str())
	mut native := [1, 2]
	println(py2v_integer_sum1([py2v_list_pop1[int](mut native, 0), 99], 0, 'list_pop_index_regressions.py:34'))
	mut @shared := pyrt.list_ref[int]([1, 2])
	shared_alias := @shared
	println((py2v_list_pop1[int](mut @shared.items, 0)).str())
	mut bool_true := [11, 22, 33]
	println(py2v_list_pop1[int](mut bool_true, int(true)))
	mut bool_false := [4, 5, 6]
	println('${py2v_list_pop1[int](mut bool_false, int(false))} ${bool_false}')
	mut ordered := [10, 20, 30]
	println('${py2v_list_pop1[int](mut ordered, 0)} ${py2v_list_pop1[int](mut ordered, 0)} ${ordered}')
}
