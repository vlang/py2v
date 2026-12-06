module main

import pyrt

type Any = pyrt.Value

pub struct Row {
pub mut:
	val Any
	n   int
}

fn main() {
	a := {
		'val': 5
		'n':   1
	}
	b := {
		'val': 5
		'n':   1
	}
	println(if a == b { 'True' } else { 'False' })
}
