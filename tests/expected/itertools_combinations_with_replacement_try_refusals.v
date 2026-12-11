module main

import arrays

// TODO(py2v): 5 except handler(s) need a V Result equivalent:
//   except IndexError (1 stmt)
//   except MemoryError (1 stmt)
//   except OverflowError (1 stmt)
//   except TypeError (1 stmt)
//   except ValueError (1 stmt)

fn stepped(step int) {
	for t in combinations_with_replacement(py2v_range_array1(py2v_range_bound1(0), py2v_range_bound1(3), py2v_range_bound1(step)), 2) {
		println(t.len)
	}
	// except handlers are not translated: see the TODO(py2v) note above
	//   except ValueError: 1 statement(s) need an `or { ... }` equivalent
}

fn negative(size int) {
	for t in combinations_with_replacement('abc', size) {
		println(t.len)
	}
	// except handlers are not translated: see the TODO(py2v) note above
	//   except ValueError: 1 statement(s) need an `or { ... }` equivalent
}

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
	for out_of_bounds in combinations_with_replacement('abc', 2) {
		println(out_of_bounds[2])
	}
	// except handlers are not translated: see the TODO(py2v) note above
	//   except IndexError: 1 statement(s) need an `or { ... }` equivalent
	for minimum in combinations_with_replacement('abc', 0) {
		println(arrays.min(minimum) or { panic('!') })
	}
	// except handlers are not translated: see the TODO(py2v) note above
	//   except ValueError: 1 statement(s) need an `or { ... }` equivalent
	for maximum in combinations_with_replacement('abc', 0) {
		println(arrays.max(maximum) or { panic('!') })
	}
	// except handlers are not translated: see the TODO(py2v) note above
	//   except ValueError: 1 statement(s) need an `or { ... }` equivalent
	for negative_size in combinations_with_replacement('abc', -1) {
		println(negative_size.len)
	}
	// except handlers are not translated: see the TODO(py2v) note above
	//   except ValueError: 1 statement(s) need an `or { ... }` equivalent
	for wrong_type in combinations_with_replacement('abc', none) {
		println(wrong_type.len)
	}
	// except handlers are not translated: see the TODO(py2v) note above
	//   except TypeError: 1 statement(s) need an `or { ... }` equivalent
	for out_of_range_size in combinations_with_replacement('abc', py2v_unsupported_wide_integer('this use has no proven unsigned lowering')) {
		println(out_of_range_size.len)
	}
	// except handlers are not translated: see the TODO(py2v) note above
	//   except OverflowError: 1 statement(s) need an `or { ... }` equivalent
	for allocation_size in combinations_with_replacement('abc', i64(9223372036854775807)) {
		println(allocation_size.len)
	}
	// except handlers are not translated: see the TODO(py2v) note above
	//   except MemoryError: 1 statement(s) need an `or { ... }` equivalent
	stepped(0)
	negative(-1)
}
