module main

import math
import pyrt
import arrays

type Any = pyrt.Value

fn is_even(number int) bool {
	return math.modulo_floored[int](number, 2) == 0
}

fn shout(word string) string {
	return pyrt.to_str(pyrt.invoke(pyrt.box(word), 'upper')) + '!'
}

fn describe(flag bool) string {
	return if flag { 'yes' } else { 'no' }
}

fn best(weights []int, capacity int, index int) int {
	if index >= weights.len || capacity <= 0 {
		return 0
	}
	return arrays.max([best(weights, capacity, index + 1), weights[index]]) or { panic('!') }
}

fn first_even(values []Any) string {
	if is_even(pyrt.to_exact_int(values[0])) {
		return 'even'
	}
	return 'odd'
}

fn greet(names []Any) string {
	return shout(pyrt.to_str(names[1]))
}

fn flag_text(flags []bool) string {
	return describe(flags[0]) + ' ' + describe(flags[1])
}

fn remaining(weights []Any, capacity int, index int) int {
	return best([1, 5, 3], pyrt.to_exact_int(pyrt.minus(pyrt.box(capacity), weights[index])), index)
}

fn main() {
	println([(first_even([pyrt.box(4), pyrt.box('x')].map(Any(it)))).str(),
		(first_even([pyrt.box(7), pyrt.box('y')].map(Any(it)))).str()].join(' '))
	println([(greet(['a', 'bob'].map(Any(it)))).str(),
		(greet([pyrt.box(1), pyrt.box('x')].map(Any(it)))).str()].join(' '))
	println(flag_text([true, false]))
	println([(remaining([2, 4].map(Any(it)), 10, 0)).str(),
		(remaining([pyrt.box(3), pyrt.box('x')].map(Any(it)), 9, 0)).str()].join(' '))
	println((if is_even(10) { 'True' } else { 'False' }).str() + ' ' + (shout('native')).str() + ' ' + (describe(1 > 2)).str())
}
