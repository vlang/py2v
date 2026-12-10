module main

// Rectangle as a dataclass
pub struct Rectangle {
pub mut:
	height int
	length int
}

fn (self Rectangle) is_square() bool {
	return self.height == self.length
}

fn (self Rectangle) str() string {
	return 'Rectangle(height=${self.height}, length=${self.length})'
}

fn show() {
	mut r := Rectangle{
		height: 1
		length: 1
	}
	assert r.is_square()
	r = Rectangle{
		height: 1
		length: 2
	}
	assert !r.is_square()
	println(r.height)
	println(r.length)
}

fn main() {
	show()
}
