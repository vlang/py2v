module main

fn and_gate(inputs ...int) int {
	return int(inputs.all(py2v_truth1(it)))
}

fn or_gate(inputs ...int) int {
	return int(inputs.any(py2v_truth1(it)))
}

fn nonzero(a f64, b f64, c f64) bool {
	return [a, b, c].all(py2v_truth1(it))
}

fn some_text(items []string) bool {
	return items.any(py2v_truth1(it))
}

fn all_flags(flags []bool) bool {
	return flags.all(it)
}

fn rows_filled(rows [][]int) bool {
	return rows.all(py2v_truth1(it))
}

fn py2v_truth1[T](value T) bool {
	$if T is bool {
		return value
	} $else $if T is rune {
		return true
	} $else $if T is $int || T is $float {
		return value != 0
	} $else $if T is string || T is $array || T is $map {
		return value.len > 0
	} $else {
		$compile_error('py2v_unsupported_truth_value: all() and any() need bool, number, str, list or dict elements')
	}
}

fn main() {
	nums := [3, 1, 2]
	empty := []int{}
	println('${and_gate(1, 1, 0)} ${and_gate(1, 1)} ${or_gate(0, 0)} ${or_gate(0, 2)}')
	println((if nonzero(1.0, 0.5, 2.0) { 'True' } else { 'False' }).str() + ' ' + (if nonzero(1.0, 0.0, 2.0) {
		'True'
	} else {
		'False'
	}).str())
	println((if some_text(['', '']) { 'True' } else { 'False' }).str() + ' ' + (if some_text(['',
		'x']) {
		'True'
	} else {
		'False'
	}).str())
	println((if all_flags([true, true]) { 'True' } else { 'False' }).str() + ' ' + (if all_flags([
		true,
		false,
	]) {
		'True'
	} else {
		'False'
	}).str() + ' ' + (if all_flags([]) { 'True' } else { 'False' }).str())
	println((if rows_filled([[1], [2, 3]]) { 'True' } else { 'False' }).str() + ' ' + (if rows_filled([
		[1],
		[],
	]) {
		'True'
	} else {
		'False'
	}).str())
	println((if nums.map(it > 0).all(it) { 'True' } else { 'False' }).str() + ' ' + (if nums.map(it > 2).any(it) {
		'True'
	} else {
		'False'
	}).str() + ' ' + (if empty.any(py2v_truth1(it)) { 'True' } else { 'False' }).str() + ' ' + (if empty.all(py2v_truth1(it)) {
		'True'
	} else {
		'False'
	}).str())
}
