module main

pub struct Py2v_item {
pub mut:
	n int
}

fn (mut self Py2v_item) init(n int) {
	self.n = n
}

pub fn py2v_new_py2v_item(n int) Py2v_item {
	mut py2v_instance := Py2v_item{}
	py2v_instance.init(n)
	return py2v_instance
}

fn get(n int) ?Py2v_item {
	return if n != 0 { py2v_new_py2v_item(n) } else { none }
}

fn py2v_optional_default_object_text1[T](value T) string {
	$if T is $option {
		if value == none { return 'None' }
	}
	flush_stdout()
	eprintln('py2v unsupported: default Python object representation requires runtime identity')
	exit(1)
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
	println((py2v_optional_default_object_text1(get(0))).str() + ' ' + ('${py2v_optional_default_object_text1(get(0))}').str() + ' ' + (py2v_optional_default_object_text1(get(0))).str() + ' ' + (py2v_optional_default_object_text1(get(0))).str())
	println(if py2v_string_affix1('${py2v_optional_default_object_text1(get(2))}', '<__main__.item object at 0x', 0, 9223372036854775807, false) {
		'True'
	} else {
		'False'
	})
}
