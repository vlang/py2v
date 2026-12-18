module main

import strconv

type Word = u64

const mask = u64(18446744073709551615)

fn show(n int) {
	println('${n} ${py2v_hex1(n)} ${py2v_oct1(n)}')
}

fn show_word(value u64) {
	println(('0x' + value.hex()))
}

fn custom_oct(n int) string {
	oct := fn (value int) string {
		return 'octal ' + value.str()
	}
	return oct(n)
}

fn main_func() {
	for n in [0, 1, 7, 8, 15, 16, 255, -1, -8, -42, -255] {
		show(n)
	}
	println('${py2v_hex1(true)} ${py2v_oct1(true)} ${py2v_hex1(false)} ${py2v_oct1(false)}')
	big := -(int(4611686018427387904))
	println('${py2v_hex1(big)} ${py2v_oct1(big)}')
	println('${py2v_hex1(-big)} ${py2v_oct1(-big)}')
	println('${py2v_hex1(int(-9223372036854775808))} ${py2v_oct1(int(-9223372036854775808))}')
	show_word(mask)
	text := py2v_hex1(48879)
	println('${text.to_upper()} ${py2v_oct1(64).len}')
	raw := [u8(0x41), 0x5a]
	println('${py2v_hex1(raw[0])} ${py2v_oct1(raw[1])}')
	println(custom_oct(9))
}

fn py2v_hex1[T](value T) string {
	$if T is bool {
		return if value { '0x1' } else { '0x0' }
	} $else $if T is int || T is i64 || T is i8 || T is i16 || T is i32 {
		n := i64(value)
		if n < 0 {
			return '-0x' + strconv.format_uint(u64(0) - u64(n), 16)
		}
		return '0x' + strconv.format_uint(u64(n), 16)
	} $else $if T is u64 || T is u8 || T is u16 || T is u32 {
		return '0x' + strconv.format_uint(u64(value), 16)
	} $else {
		$compile_error('py2v_unsupported_hex: native integer required')
	}
}

fn py2v_oct1[T](value T) string {
	$if T is bool {
		return if value { '0o1' } else { '0o0' }
	} $else $if T is int || T is i64 || T is i8 || T is i16 || T is i32 {
		n := i64(value)
		if n < 0 {
			return '-0o' + strconv.format_uint(u64(0) - u64(n), 8)
		}
		return '0o' + strconv.format_uint(u64(n), 8)
	} $else $if T is u8 || T is u16 || T is u32 {
		return '0o' + strconv.format_uint(u64(value), 8)
	} $else {
		$compile_error('py2v_unsupported_oct: native integer required')
	}
}

fn main() {
	main_func()
}
