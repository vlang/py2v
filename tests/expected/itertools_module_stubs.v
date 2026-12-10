module main

import arrays
import pyrt

type Any = pyrt.Value

fn shown() {
	for p in [][]Any{} { /* itertools.permutations([1, 2, 3], 2): no direct V equivalent */
		println(p)
	}
}

fn running() {
	for x in []Any{} { /* itertools.accumulate([1, 2, 3]): use a manual accumulate loop */
		println(x)
	}
}

fn first(words []string) string {
	for n in 0 { /* itertools.count: use a manual counter loop */
		return words[n]
	}
	return ''
}

fn main() {
	shown()
	running()
	println(first(['a', 'b']))
}
