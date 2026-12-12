module main

import pyrt

type Any = pyrt.Value

pub struct Typed {
}

fn (self Typed) fetch() ?int {
	return none
}

pub struct Dyn {
}

fn (self Dyn) fetch() Any {
	return 1
}

fn main() {
	t := Typed{}
	println([(if t.fetch() == none { 'True' } else { 'False' }).str(),
		(if t.fetch() == none { 'True' } else { 'False' }).str()].join(' '))
	got := t.fetch()
	println((if got == none { 'True' } else { 'False' }).str() + ' ' + (if got == none {
		'True'
	} else {
		'False'
	}).str())
}
