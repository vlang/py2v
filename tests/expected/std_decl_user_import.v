module main

pub struct Tester {
}

fn (self Tester) testmod() {
	println('RUN')
}

fn import____(name string) Tester {
	return Tester{}
}

fn main() {
	import____('doctest').testmod()
}
