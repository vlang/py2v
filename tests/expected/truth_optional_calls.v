module main

fn text(label string, value ?string) ?string {
	println(label)
	return value
}

fn main() {
	if (text('none', none) or { '' }) != '' {
		println('bad-none')
	}
	if !((text('empty', '') or { '' }) != '') {
		println('empty')
	}
	println(if (text('set', 'yes') or { '' }) != '' { 1 } else { 0 })
	for (text('loop', none) or { '' }) != '' {
		println('bad-loop')
	}
	println(if !((text('first', '') or { '' }) != '' || (text('second', 'ok') or { '' }) != '') {
		'True'
	} else {
		'False'
	})
}
