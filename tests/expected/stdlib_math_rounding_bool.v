module main

import math

fn py2v_math_ceil1[T](x T) int {
	$if T is bool {
		return if x { 1 } else { 0 }
	} $else $if T is int {
		return x
	} $else $if T is i64 {
		if x < i64(math.minof[int]()) || x > i64(math.maxof[int]()) {
			panic('math.ceil result is outside native int range')
		}
		return int(x)
	} $else $if T is f64 {
		rounded := math.ceil(x)
		limit := -f64(math.minof[int]())
		if !(rounded >= -limit && rounded < limit) {
			panic('math.ceil result is outside native int range')
		}
		return int(rounded)
	} $else {
		$compile_error('math.ceil requires a native int or float')
	}
}

fn py2v_math_trunc1[T](x T) int {
	$if T is bool {
		return if x { 1 } else { 0 }
	} $else $if T is int {
		return x
	} $else $if T is i64 {
		if x < i64(math.minof[int]()) || x > i64(math.maxof[int]()) {
			panic('math.trunc result is outside native int range')
		}
		return int(x)
	} $else $if T is f64 {
		rounded := math.trunc(x)
		limit := -f64(math.minof[int]())
		if !(rounded >= -limit && rounded < limit) {
			panic('math.trunc result is outside native int range')
		}
		return int(rounded)
	} $else {
		$compile_error('math.trunc requires a native int or float')
	}
}

fn main() {
	println('${py2v_math_ceil1(true)} ${py2v_math_trunc1(false)} ${py2v_math_ceil1(false)} ${py2v_math_trunc1(true)}')
	println('${py2v_math_ceil1(-2.5)} ${py2v_math_trunc1(-2.5)} ${py2v_math_ceil1(f64(7) / 2)} ${py2v_math_trunc1(f64(7) / 2)}')
}
