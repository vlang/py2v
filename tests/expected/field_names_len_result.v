module main

pub struct Flag {
}

fn (self Flag) len() bool {
	return true
}

fn py2v_class_len1[T](value T) int {
	$if T is bool {
		return if value { 1 } else { 0 }
	} $else $if T is $int {
		$if T is u64 {
			if value > u64(9223372036854775807) {
				flush_stdout()
				eprintln('py2v_unsupported_class_len: __len__ exceeds Py_ssize_t')
				exit(1)
			}
		} $else {
			if value < 0 {
				flush_stdout()
				eprintln('py2v_unsupported_class_len: __len__ returned negative')
				exit(1)
			}
		}
		return int(value)
	} $else {
		$compile_error('py2v_unsupported_class_len: __len__ must return int')
	}
}

fn main() {
	println([(py2v_class_len1(Flag{}.len())).str(), (py2v_class_len1(Flag{}.len()) + 1).str()].join(' '))
}
