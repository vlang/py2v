module main

import arrays
import math
import pyrt

type Any = pyrt.Value

fn main() {
	fs := ['inf'.f64(), 1.0]
	ks := [1, 2]
	println(arrays.group(fs, ks).map(int(f) + k))
	words := ['ab', 'c']
	println(arrays.group(words, ks).map(int(w.runes()[0]) + k))
	println(arrays.group(words, ks).map(w.f64() + k))
	println(arrays.group(fs, ks).map(int(math.round_to_even(f64(f))) + k))
	ones := [1]
	twos := [2]
	println(arrays.group(ones, twos).map(f64(a)))
	println(arrays.group(ones, twos).map(math.abs(a)))
	println(arrays.group(ones, twos).map(a.str()).join('/'))
	lowest := [i64(-9223372036854775808)]
	println((fn () [][]Any {
		mut r := [][]Any{}
		for i, v in lowest { r << [Any(i), v] }
		return r
	}()).map(math.abs(x)))
	infinite := ['inf'.f64()]
	println([
		((fn () [][]Any {
			mut r := [][]Any{}
			for i, v in infinite { r << [Any(i), v] }
			return r
		}()).map(x)).str(),
		((fn () [][]Any {
			mut r := [][]Any{}
			for i, v in infinite { r << [Any(i), v] }
			return r
		}()).map(x)).str(),
	].join(' '))
}
