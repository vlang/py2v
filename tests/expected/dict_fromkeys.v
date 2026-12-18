module main

import pyrt

pub struct Tally {
pub mut:
	counts map[string]int
}

fn (mut self Tally) init() {
	self.counts = map[string]int{}
}

fn (mut self Tally) fromkeys(keys []string, value int) int {
	for key in keys {
		self.counts[key] = value
	}
	return self.counts.len
}

pub fn py2v_new_tally() Tally {
	mut py2v_instance := Tally{}
	py2v_instance.init()
	return py2v_instance
}

fn word_counts(words []string) map[string]int {
	mut seen := py2v_map_fromkeys1[string, int](words, 0)
	for word in words {
		seen[py2v_map_key1(seen, word)] = py2v_integer_add1(seen[py2v_map_key1(seen, word)], 1, 'dict_fromkeys.py:14', 'addition')
	}
	return seen
}

fn choose(flag bool) map[string]string {
	keys := ['a', 'b']
	return py2v_map_fromkeys1[string, string](keys, if flag { 'on' } else { 'off' })
}

fn main_func() {
	mut d := py2v_map_fromkeys1[string, int](['a', 'b', 'a'], 0)
	d[py2v_map_key1(d, 'a')] += 5
	println(d)
	mut flags := py2v_map_fromkeys1[int, bool]([1, 2, 3], false)
	flags[2] = true
	println(py2v_container_text1(flags))
	keys := ['x1', 'x2']
	labels := py2v_map_fromkeys1[string, string](keys, 'x')
	println(labels)
	println(labels.len)
	empty := []string{}
	println(py2v_map_fromkeys1[string, f64](empty, 1.5))
	println(word_counts(['p', 'q', 'p']))
	println('${choose(true)} ${choose(false)}')
	println(py2v_container_text1(py2v_map_fromkeys1[int, bool]([7], true)))
	mut tally := py2v_new_tally()
	println(tally.fromkeys(['m', 'n'], 3))
	println(tally.counts)
}

fn py2v_map_fromkeys1[K, V](keys []K, value V) map[K]V {
	mut out := map[K]V{}
	for key in keys {
		out[key] = value
	}
	return out
}

fn py2v_map_key1[K, V](m map[K]V, key K) K {
	if key !in m { pyrt.fail(pyrt.key_error(pyrt.box(key))) }
	return key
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

fn py2v_container_text1[T](value T) string {
	$if T is bool {
		return if value { 'True' } else { 'False' }
	} $else $if T is int || T is i64 || T is u64 {
		return value.str()
	} $else $if T is string {
		return py2v_quoted_text1(value)
	} $else $if T is $array {
		mut items := []string{cap: value.len}
		for item in value {
			items << py2v_container_text1(item)
		}
		return '[' + items.join(', ') + ']'
	} $else $if T is $map {
		mut items := []string{cap: value.len}
		for key, item in value {
			items << py2v_container_text1(key) + ': ' + py2v_container_text1(item)
		}
		return '{' + items.join(', ') + '}'
	} $else {
		$compile_error('py2v_unsupported_container_text: Python text of a list or dict needs bool, int or str items')
	}
}

fn main() {
	main_func()
}
