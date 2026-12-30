module main

import arrays

fn stepped_walrus(n int) []int {
	up := (fn [n] () []int {
		mut result := []int{}
		py2v_range_start1 := int(1)
		py2v_range_stop2 := int(n)
		py2v_range_step3 := int(2)
		if py2v_range_step3 == 0 { panic('ValueError: range() arg 3 must not be zero') }
		for x := py2v_range_start1; if py2v_range_step3 > 0 {
			x < py2v_range_stop2
		} else {
			x > py2v_range_stop2
		}; x = py2v_range_next1(x, py2v_range_stop2, py2v_range_step3) {
			y := py2v_integer_mul1(x, 10, 'walrus_range_step.py:2', 'multiplication')
			if y > 10 {
				result << y
			}
		}
		return result
	})()
	down := (fn [n] () []int {
		mut result := []int{}
		py2v_range_start4 := int(n)
		py2v_range_stop5 := int(0)
		py2v_range_step6 := int(-2)
		if py2v_range_step6 == 0 { panic('ValueError: range() arg 3 must not be zero') }
		for x := py2v_range_start4; if py2v_range_step6 > 0 {
			x < py2v_range_stop5
		} else {
			x > py2v_range_stop5
		}; x = py2v_range_next1(x, py2v_range_stop5, py2v_range_step6) {
			y := x + 1
			if y > 2 {
				result << y
			}
		}
		return result
	})()
	return arrays.append[int](up, down)
}

fn main_func() {
	println(stepped_walrus(8))
}

fn py2v_range_next1(current int, stop int, step int) int {
	if step > 0 {
		if u64(step) >= u64(stop) - u64(current) {
			return stop
		}
	} else if u64(0) - u64(step) >= u64(current) - u64(stop) {
		return stop
	}
	return current + step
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

fn main() {
	main_func()
}
