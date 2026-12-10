module main

pub struct Holder {
pub mut:
	template string
}

fn (mut self Holder) init() {
	self.template = '{{{}}}'
}

pub fn py2v_new_holder() Holder {
	mut py2v_instance := Holder{}
	py2v_instance.init()
	return py2v_instance
}

fn show_named(template string) string {
	mut alternate := 'unused'
	alternate = template
	return 'hello 🙂'
}

fn py2v_slice_step1[T](values []T, lower ?int, upper ?int, step int) []T {
	if step == 0 {
		panic('ValueError: slice step cannot be zero')
	}
	n := values.len
	min_index := if step < 0 { -1 } else { 0 }
	max_index := if step < 0 { n - 1 } else { n }
	mut start := if step < 0 { max_index } else { min_index }
	mut stop := if step < 0 { min_index } else { max_index }
	if bound := lower {
		offset := if bound < 0 { bound + n } else { bound }
		start = if offset < min_index {
			min_index
		} else if offset > max_index {
			max_index
		} else {
			offset
		}
	}
	if bound := upper {
		offset := if bound < 0 { bound + n } else { bound }
		stop = if offset < min_index {
			min_index
		} else if offset > max_index {
			max_index
		} else {
			offset
		}
	}
	mut result := []T{}
	for index := start; if step < 0 { index > stop } else { index < stop }; index += step {
		result << values[index]
		if (step < 0 && step <= stop - index) || (step > 0 && step >= stop - index) {
			break
		}
	}
	return result
}

fn main() {
	holder := py2v_new_holder()
	println('{é}')
	template := '{0!r}'
	println("'é'")
	capital := 'İ'
	println('i̇')
	println("value=b''")
	println(show_named('hello {name}'))
	println(py2v_slice_step1('éaé🙂'.runes(), ?int(none), ?int(none), -2).string())
}
