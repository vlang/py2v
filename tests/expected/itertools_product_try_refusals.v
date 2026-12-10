module main

import arrays
import pyrt

// TODO(py2v): 2 except handler(s) need a V Result equivalent:
//   except IndexError (1 stmt)
//   except ValueError (1 stmt)

type Any = pyrt.Value

fn stepped(n int) {
	for t in product([1].map(Any(it)), py2v_range_array1(py2v_range_bound1(0), py2v_range_bound1(3), py2v_range_bound1(n))) {
		println('${t[0]} ${t[1]}')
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
	for t in product([4].map(Any(it)), [8].map(Any(it))) {
		println(t[2])
	}
	// except handlers are not translated: see the TODO(py2v) note above
	//   except IndexError: 1 statement(s) need an `or { ... }` equivalent
	for t in product([1, 2].map(Any(it)), 0) {
		println(arrays.min(t) or { panic('!') })
	}
	// except handlers are not translated: see the TODO(py2v) note above
	//   except ValueError: 1 statement(s) need an `or { ... }` equivalent
	stepped(0)
}
