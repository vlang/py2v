module main

fn put(n int, mut xs []int) {
	xs << n
	println(xs)
}

fn main() {
	mut py2v_default_1 := [int(0)]
	mut other := [int(9)]
	put(1, mut py2v_default_1)
	put(7, mut other)
	put(3, mut py2v_default_1)
	println(other)
}
