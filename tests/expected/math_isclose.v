module main

import math

fn near(a f64, b f64, tolerance f64) bool {
	return py2v_math_isclose1(a, b, tolerance, 0.0, false)
}

fn main_func() {
	inf := 'inf'.f64()
	nan := 'nan'.f64()
	small := 3
	wide := int(1000000000000)
	println([
		(if py2v_math_isclose1(1.0, 1.0 + 1e-10, 1e-9, 0.0, false) { 'True' } else { 'False' }).str(),
		(if py2v_math_isclose1(1.0, 1.0001, 1e-9, 0.0, false) { 'True' } else { 'False' }).str(),
	].join(' '))
	println([
		(if py2v_math_isclose1(0.1 + 0.2, 0.3, 1e-9, 0.0, false) { 'True' } else { 'False' }).str(),
		(if py2v_math_isclose1(2.0, 2.0000001, 1e-9, 0.0, false) { 'True' } else { 'False' }).str(),
	].join(' '))
	println([
		(if py2v_math_isclose1(small, 3, 1e-9, 0.0, false) { 'True' } else { 'False' }).str(),
		(if py2v_math_isclose1(small, 3.0000000001, 1e-9, 0.0, false) { 'True' } else { 'False' }).str(),
		(if py2v_math_isclose1(1, 2, 1e-9, 0.0, false) { 'True' } else { 'False' }).str(),
	].join(' '))
	println([
		(if py2v_math_isclose1(wide, f64(wide + 1), 1e-9, 0.0, false) { 'True' } else { 'False' }).str(),
		(if py2v_math_isclose1(wide, f64(int(1000000010000)), 1e-9, 0.0, false) {
			'True'
		} else {
			'False'
		}).str(),
	].join(' '))
	println([
		(if py2v_math_isclose1(1.0, 1.0, 1e-9, 0.0, false) { 'True' } else { 'False' }).str(),
		(if py2v_math_isclose1(0.0, 1e-12, 1e-09, 1e-9, true) { 'True' } else { 'False' }).str(),
		(if py2v_math_isclose1(if small == 3 { 1.0 } else { 0.0 }, 1, 1e-9, 0.0, false) {
			'True'
		} else {
			'False'
		}).str(),
	].join(' '))
	println([
		(if py2v_math_isclose1(5, 5, 0.0, 0.0, false) { 'True' } else { 'False' }).str(),
		(if py2v_math_isclose1(0.0, -0.0, 0.0, 0.0, false) { 'True' } else { 'False' }).str(),
	].join(' '))
	println([
		(if py2v_math_isclose1(100, 101, 0.01, 0.0, false) { 'True' } else { 'False' }).str(),
		(if py2v_math_isclose1(100.0, 102.0, 0.01, 0.0, false) { 'True' } else { 'False' }).str(),
	].join(' '))
	println((if py2v_math_isclose1(1.0, 1.2, 0.25, 1e-9, true) { 'True' } else { 'False' }).str() + ' ' + (if py2v_math_isclose1(1.0, 1.3, 0.25, 0.0, true) {
		'True'
	} else {
		'False'
	}).str())
	println([
		(if py2v_math_isclose1(10.0, 11.0, 0.05, 1.0, false) { 'True' } else { 'False' }).str(),
		(if near(1.0, 1.05, 0.1) { 'True' } else { 'False' }).str(),
	].join(' '))
	println([
		(if py2v_math_isclose1(1e-12, 0.0, 1e-9, 0.0, false) { 'True' } else { 'False' }).str(),
		(if py2v_math_isclose1(1e-12, 0.0, 1e-09, 1e-9, true) { 'True' } else { 'False' }).str(),
	].join(' '))
	println([
		(if py2v_math_isclose1(-1e-10, 1e-10, 0.5, 0.0, false) { 'True' } else { 'False' }).str(),
		(if py2v_math_isclose1(-1e-10, 1e-10, 1e-09, 1e-9, true) { 'True' } else { 'False' }).str(),
	].join(' '))
	println([
		(if py2v_math_isclose1(inf, inf, 1e-9, 0.0, false) { 'True' } else { 'False' }).str(),
		(if py2v_math_isclose1(-inf, -inf, 1e-9, 0.0, false) { 'True' } else { 'False' }).str(),
		(if py2v_math_isclose1(inf, -inf, 1e-9, 0.0, false) { 'True' } else { 'False' }).str(),
	].join(' '))
	println([
		(if py2v_math_isclose1(inf, 1e+308, inf, 1e-9, true) { 'True' } else { 'False' }).str(),
		(if py2v_math_isclose1(-inf, -1e+308, 1.0, 0.0, false) { 'True' } else { 'False' }).str(),
	].join(' '))
	println([
		(if py2v_math_isclose1(nan, nan, 1e-9, 0.0, false) { 'True' } else { 'False' }).str(),
		(if py2v_math_isclose1(nan, 1.0, inf, 1e-9, true) { 'True' } else { 'False' }).str(),
	].join(' '))
	println([
		(if py2v_math_isclose1(1.0, 1.0, nan, 0.0, false) { 'True' } else { 'False' }).str(),
		(if py2v_math_isclose1(1.0, 1.1, nan, nan, false) { 'True' } else { 'False' }).str(),
	].join(' '))
	pairs := [[1.0, 1.0 + 1e-12], [1.0, 1.1], [-2.5, -2.5]]
	py2v_seq1 := pairs
	for py2v_item2 in py2v_seq1 {
		if py2v_item2.len != 2 { panic('ValueError: wrong number of values to unpack') }
		a := py2v_item2[0]
		b := py2v_item2[1]
		println(if py2v_math_isclose1(a, b, 1e-9, 0.0, false) { 'True' } else { 'False' })
	}
}

fn py2v_math_isclose1(a f64, b f64, first f64, second f64, absolute_first bool) bool {
	rel, abs := if absolute_first { second, first } else { first, second }
	if rel < 0 || abs < 0 {
		panic('ValueError: tolerances must be non-negative')
	}
	if a == b {
		return true
	}
	if math.is_inf(a, 0) || math.is_inf(b, 0) {
		return false
	}
	diff := math.abs(b - a)
	return diff <= math.abs(rel * b) || diff <= math.abs(rel * a) || diff <= abs
}

fn main() {
	main_func()
}
