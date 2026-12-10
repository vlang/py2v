module main

fn f() int {
	return a
}

fn main() {
	a := late + 3
	late := 2
	println(f())
}
