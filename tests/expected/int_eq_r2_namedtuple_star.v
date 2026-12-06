module main

import pyrt

type Any = pyrt.Value

pub struct Pair {
pub mut:
	a Any
	b int
}

fn main() {
	println((if Pair{
		a: 5
		b: 1
	} == Pair{
		a: 5
		b: 1
	} {
		'True'
	} else {
		'False'
	}).str() + ' ' + (if Pair{
		a: 5
		b: 1
	} != Pair{
		a: 5
		b: 2
	} {
		'True'
	} else {
		'False'
	}).str())
}
