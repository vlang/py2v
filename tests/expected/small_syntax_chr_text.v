module main

fn decode(encoded []int) string {
	return encoded.map(rune(it + 96).str()).join('')
}

fn spaced(codes []int) string {
	return codes.map(rune(it).str()).join('-')
}

fn upper(word string) string {
	return word.split('').map(if 'a' <= it && it <= 'z' {
		rune(int(it.runes()[0]) - 32).str()
	} else {
		it
	}).join('')
}

fn swap_case_at(word string, i int) string {
	return py2v_slice_step1(word.runes(), ?int(none), i, 1).string() + rune(int((py2v_string_index1(word, i, none) or { panic(err) }).runes()[0]) - 32).str() + py2v_slice_step1(word.runes(), i + 1, ?int(none), 1).string()
}

fn pair(a int, b int) string {
	return rune(a).str() + rune(b).str()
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

fn py2v_string_index1(value string, index i64, index_error ?IError) !string {
	chars := value.runes()
	offset := if index < 0 { i64(chars.len) + index } else { index }
	if offset < 0 || offset >= i64(chars.len) {
		return index_error or { error('IndexError: string index out of range') }
	}
	return chars[int(offset)].str()
}

fn main() {
	println(decode([13, 25, 14, 1, 13, 5]))
	println(spaced([72, 105, 33]))
	println(upper('hello World 42'))
	println((swap_case_at('python', 0)).str() + ' ' + (swap_case_at('python', 3)).str())
	println(pair(80, 121))
}
