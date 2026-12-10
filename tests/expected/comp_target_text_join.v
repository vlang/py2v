module main

import arrays

@[inline]
fn py2v_range_bound1[T](value T) int {
	$if T is $int || T is bool {
		return int(value)
	} $else $if T is $sumtype {
		$for variant in T.variants {
			$if variant is $int || variant is bool {
				if value is variant {
					return int(value)
				}
			}
		}
		panic('TypeError: range needs integer bounds')
	} $else {
		$compile_error('py2v_unsupported_range_bound: range needs integer bounds')
	}
}

fn py2v_range_array1(start int, stop int, step int) []int {
	if step == 0 {
		panic('ValueError: range() arg 3 must not be zero')
	}
	mut values := []int{}
	for current := start; if step > 0 { current < stop } else { current > stop }; current += step {
		values << current
		if step > 0 {
			if u64(step) >= u64(stop) - u64(current) { break }
		} else if u64(0) - u64(step) >= u64(current) - u64(stop) {
			break
		}
	}
	return values
}

fn main() {
	words := ["it's", 'a']
	marks := ['!', '?']
	println(py2v_range_array1(0, py2v_range_bound1(arrays.min([words.len, marks.len]) or { panic('!') }), 1).map(words[it] + marks[it]).join('-'))
	println((arrays.min(py2v_range_array1(0, py2v_range_bound1(words.len), 1).map(words[it])) or { panic('!') }).str() + ' ' + (arrays.max(py2v_range_array1(0, py2v_range_bound1(words.len), 1).map(words[it])) or { panic('!') }).str())
}
