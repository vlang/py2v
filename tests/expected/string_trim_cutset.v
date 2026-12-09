module main

fn trim(value string, cutset string) string {
	return value.trim(cutset)
}

fn main() {
	println('34567')
	println('x012')
	println('102x')
	println('êxê')
	println('e')
	println(' abc ')
	println('text')
	println('text ')
	println(' text')
	println(trim('🙂abc🙂', '🙂'))
}
