module main

fn all(xs []int) bool {
	return false
}

fn any_(xs []int) bool {
	return false
}

fn chr(n int) string {
	return 'x'.repeat(n)
}

fn main() {
	println([(if all([1]) { 'True' } else { 'False' }).str(),
		(if any_([1]) { 'True' } else { 'False' }).str()].join(' '))
	println(([1, 2].map(chr(it)).join('')).str() + ' ' + (chr(2) + 'y').str())
}
