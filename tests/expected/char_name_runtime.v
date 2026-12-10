module main

import pyrt

fn shout(char_ string) string {
	return pyrt.to_str(pyrt.invoke(pyrt.box(char_), 'upper')) + '!'
}

fn main() {
	println(shout('a'))
	println(shout('ß'))
}
