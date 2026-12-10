module main

fn count(start int) []int {
	return [start, py2v_integer_mul1(start, 10, 'itertools_own_definitions.py:5', 'multiplication')]
}

fn permutations(items []int, r int) []int {
	return items.map(py2v_integer_mul1(it, r, 'itertools_own_definitions.py:9', 'multiplication'))
}

fn combinations(items string, r int) []string {
	return [py2v_slice_step1(items.runes(), ?int(none), r, 1).string(),
		py2v_slice_step1(items.runes(), r, ?int(none), 1).string()]
}

fn combinations_with_replacement(items []int, r int) []int {
	return items.map(it + r)
}

fn product(first []int, second []int) []int {
	return [first.len, second.len]
}

fn main_func() {
	for n in count(3) {
		println(n)
	}
	for p in permutations([1, 2, 3], 2) {
		println(p)
	}
	for c in combinations('abc', 2) {
		println(c)
	}
	for w in combinations_with_replacement([4, 5], 2) {
		println(w)
	}
	for q in product([1], [2, 3]) {
		println(q)
	}
}

@[noreturn]
fn py2v_integer_overflow1(site string, operation string) {
	flush_stdout()
	eprintln('py2v_integer_overflow: ${site}: ${operation} exceeds the V int range')
	exit(1)
}

@[inline]
fn py2v_integer_mul1(a int, b int, site string, operation string) int {
	max := int(9223372036854775807)
	min := -max - 1
	if (a > 0 && ((b > 0 && a > max / b) || b < min / a)) || (a < 0 && ((b > 0 && a < min / b) || (b < 0 && a < max / b))) {
		py2v_integer_overflow1(site, operation)
	}
	return a * b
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
	main_func()
}
