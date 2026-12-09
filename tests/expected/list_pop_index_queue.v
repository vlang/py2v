module main

import pyrt

fn drain(start int) int {
	mut queue := [start]
	mut seen := 0
	for queue.len > 0 {
		node := py2v_list_pop1[int](mut queue, 0)
		seen = py2v_integer_add1(seen, 1, 'list_pop_index_queue.py:6', 'addition')
		if node < 3 {
			queue << node + 1
		}
	}
	return seen
}

fn bfs(graph map[int][]int, start int) []int {
	mut order := []int{}
	mut visited := [false].repeat(graph.len)
	visited[start] = true
	mut queue := [start]
	for queue.len > 0 {
		node := py2v_list_pop1[int](mut queue, 0)
		order << node
		for neighbor in graph[py2v_map_key1(graph, node)] {
			if !visited[neighbor] {
				visited[neighbor] = true
				queue << neighbor
			}
		}
	}
	return order
}

fn josephus(n int, k int) int {
	mut circle := py2v_range_array1(py2v_range_bound1(1), py2v_range_bound1(n + 1), 1)
	mut current := 0
	for circle.len > 1 {
		current = py2v_integer_mod1(int(int(py2v_integer_add1(current, k, 'list_pop_index_queue.py:31', 'addition')) - 1), circle.len, 'list_pop_index_queue.py:31')
		py2v_list_pop1(mut circle, current)
	}
	return circle[0]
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

fn py2v_map_key1[K, V](m map[K]V, key K) K {
	if key !in m { pyrt.fail(pyrt.key_error(pyrt.box(key))) }
	return key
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

@[inline]
fn py2v_integer_mod1(a int, b int, _ string) int {
	if b == 0 { panic('ZeroDivisionError: integer modulo by zero') }
	if b == -1 { return 0 }
	r := a % b
	adjust := r != 0 && (r < 0) != (b < 0)
	return if adjust { r + b } else { r }
}

fn main() {
	println(drain(0))
	println(bfs(map[int][]int{
		0: [1, 2]
		1: [3]
		2: [3]
		3: []
	}, 0))
	println(josephus(7, 3))
}
