module main

import pyrt

type Any = pyrt.Value

pub struct BaseRow {
pub mut:
	val Any
}

pub struct SubRow {
	BaseRow
pub mut:
	n int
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
