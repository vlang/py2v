module main

import arrays
import pyrt

type Any = pyrt.Value

fn main() {
	words := ["it's", 'a']
	marks := ['!', '?']
	println((fn () [][]Any {
		mut r := [][]Any{}
		for i, v in words { r << [Any(i), v] }
		return r
	}()).map(w))
	println(arrays.group(words, marks).map(w + m))
}
