module main

pub struct Box {
pub mut:
	n int
}

fn (mut self Box) init(n int) {
	self.n = n
}

fn (self Box) str() string {
	return 'Box ${self.n}'
}

pub fn py2v_new_box(n int) Box {
	mut py2v_instance := Box{}
	py2v_instance.init(n)
	return py2v_instance
}

pub struct Box_1 {
pub mut:
	n int
}

fn (mut self Box_1) init(n int) {
	self.n = n
}

pub fn py2v_new_box_1(n int) Box_1 {
	mut py2v_instance := Box_1{}
	py2v_instance.init(n)
	return py2v_instance
}

fn get(n int) ?Box_1 {
	return if n != 0 { py2v_new_box_1(n) } else { none }
}

fn boxed(n int) ?Box {
	return if n != 0 { py2v_new_box(n) } else { none }
}

fn py2v_optional_default_object_text1[T](value T) string {
	$if T is $option {
		if value == none { return 'None' }
	}
	flush_stdout()
	eprintln('py2v unsupported: default Python object representation requires runtime identity')
	exit(1)
}

fn py2v_optional_text1[T](value T) string {
	$if T is $option {
		return if v := value { py2v_optional_text1(v) } else { 'None' }
	} $else $if T is $pointer {
		return py2v_optional_text1(*value)
	} $else $if T is $array {
		mut items := []string{cap: value.len}
		for item in value {
			items << py2v_optional_repr1(item)
		}
		return '[' + items.join(', ') + ']'
	} $else $if T is $map {
		mut items := []string{cap: value.len}
		for key, item in value {
			items << py2v_optional_repr1(key) + ': ' + py2v_optional_repr1(item)
		}
		return '{' + items.join(', ') + '}'
	} $else $if T is bool {
		return if value { 'True' } else { 'False' }
	} $else $if T is $float {
		return py2v_float_text1(value)
	} $else $if T is string {
		return value
	} $else {
		$for method in T.methods {
			$if method.name == 'str' {
				return value.str()
			}
		}
		$for method in T.methods {
			$if method.name == 'py2v_dunder_repr' {
				return value.py2v_dunder_repr()
			}
		}
		$if T is $struct {
			flush_stdout()
			eprintln('py2v unsupported: default Python object representation requires runtime identity')
			exit(1)
		}
		return value.str()
	}
}

fn py2v_string_search_range1(text string, start i64, end i64) (string, int, bool) {
	chars := text.runes()
	size := i64(chars.len)
	left := if start < 0 { start + size } else { start }
	right := if end < 0 { end + size } else { end }
	lo := if left < 0 { 0 } else { left }
	hi := if right < 0 {
		i64(0)
	} else if right > size {
		size
	} else {
		right
	}
	if lo > hi {
		return '', 0, false
	}
	return chars[int(lo)..int(hi)].string(), int(lo), true
}

fn py2v_string_affix1(text string, candidate string, start i64, end i64, suffix bool) bool {
	window, _, valid := py2v_string_search_range1(text, start, end)
	if !valid {
		return false
	}
	return if suffix { window.ends_with(candidate) } else { window.starts_with(candidate) }
}

fn main() {
	println((py2v_optional_default_object_text1(get(0))).str() + ' ' + (py2v_optional_text1(boxed(1))).str() + ' ' + ('${py2v_optional_default_object_text1(get(0))}').str() + ' ' + (py2v_optional_default_object_text1(get(0))).str() + ' ' + (py2v_optional_default_object_text1(get(0))).str())
	println(if py2v_string_affix1('${py2v_optional_default_object_text1(get(2))}', '<__main__._Box object at 0x', 0, 9223372036854775807, false) {
		'True'
	} else {
		'False'
	})
}
