module main

fn f(n int) ?int {
	return if n != 0 { n } else { none }
}

fn py2v_optional_percent_int_text1[T](value T) string {
	$if T is $option {
		if v := value { return v.str() }
		flush_stdout()
		eprintln('py2v unsupported: %d on None requires TypeError')
		exit(1)
	} $else {
		return value.str()
	}
}

fn main() {
	println('${py2v_optional_percent_int_text1(f(0))}')
}
