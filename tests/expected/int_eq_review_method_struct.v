module main

import pyrt

type Any = pyrt.Value

pub struct Item {
pub mut:
	x int
}

fn (self Item) str() string {
	return 'Item(x=${self.x})'
}

pub struct Typed {
}

fn (self Typed) get() Item {
	return Item{
		x: 5
	}
}

pub struct Dyn {
}

fn (self Dyn) get() Any {
	return 1
}

fn main() {
	t := Typed{}
	println(if t.get() == Item{
		x: 5
	} {
		'True'
	} else {
		'False'
	})
}
