module main

fn joined() bool {
	return 'a' + 'b' == 'ab'
}

fn main() {
	println(if 'a' + 'b' == 'ab' { 'True' } else { 'False' })
	println(if 'ab' + 'c' != 'abc' { 'True' } else { 'False' })
	println(if joined() { 'True' } else { 'False' })
	assert 'x' + 'y' == 'xy'
	println(if 'a' + 'b' == 'ab' && 'é' + 'a' == 'éa' { 'True' } else { 'False' })
}
