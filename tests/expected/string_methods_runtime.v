module main

fn show(shout bool) {
	word := if shout { 'hello' } else { 'WORLD' }
	println(word.to_upper())
	println(word.to_lower())
}

fn main() {
	show(true)
	show(false)
}
