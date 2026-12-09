module main

fn show(text string) {
	println(text.split('').sorted())
}

fn main() {
	show('hello')
	show('bca')
}
