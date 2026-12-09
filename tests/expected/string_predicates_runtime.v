module main

fn show(flip bool) {
	digits := if flip { 'hello123' } else { '12345' }
	word := if flip { 'HELLO' } else { 'hello' }
	mixed := if flip { 'hello' } else { 'hello123' }
	blank := if flip { 'x' } else { '   ' }
	title := if flip { 'hello world' } else { 'Hello World' }
	println(if (digits.len > 0 && digits.bytes().all(fn (c u8) bool { return c.is_digit() })) {
		'True'
	} else {
		'False'
	})
	println(if (word.len > 0 && word.bytes().all(fn (c u8) bool { return c.is_letter() })) {
		'True'
	} else {
		'False'
	})
	println(if (mixed.len > 0 && mixed.bytes().all(fn (c u8) bool { return c.is_alnum() })) {
		'True'
	} else {
		'False'
	})
	println(if (blank.len > 0 && blank.bytes().all(fn (c u8) bool { return c.is_space() })) {
		'True'
	} else {
		'False'
	})
	println(if word.is_lower() { 'True' } else { 'False' })
	println(if word.is_upper() { 'True' } else { 'False' })
	println(if title.is_title() { 'True' } else { 'False' })
	println(if (digits.len > 0 && digits.bytes().all(fn (c u8) bool { return c.is_letter() })) {
		'True'
	} else {
		'False'
	})
}

fn main() {
	show(false)
	show(true)
}
