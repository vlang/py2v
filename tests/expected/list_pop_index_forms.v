module main

import strconv
import pyrt

type Any = pyrt.Value

fn int_forms() {
	mut xs := [10, 20, 30, 40, 50, 60, 70]
	a := xs.pop()
	b := py2v_list_pop1[int](mut xs, 0)
	c := py2v_list_pop1[int](mut xs, 1)
	d := py2v_list_pop1[int](mut xs, -1)
	e := py2v_list_pop1[int](mut xs, -2)
	println('${a} ${b} ${c} ${d} ${e} ${xs}')
	mut ys := [1, 2, 3, 4, 5]
	i := 2
	f := py2v_list_pop1[int](mut ys, i)
	j := -1
	g := py2v_list_pop1[int](mut ys, j)
	py2v_list_pop1[int](mut ys, 0)
	println('${f} ${g} ${ys}')
}

fn str_forms(mut words []string) string {
	first := py2v_list_pop1[string](mut words, 0)
	last := py2v_list_pop1[string](mut words, -1)
	return first + last + words.join('')
}

fn other_forms() {
	mut fs := [1.5, 2.5, 3.5]
	println('${py2v_float_text1(py2v_list_pop1[f64](mut fs, 0))} ${py2v_float_text1(py2v_list_pop1[f64](mut fs, -1))} ${fs}')
	mut bs := [true, false, true]
	println((if py2v_list_pop1[bool](mut bs, 1) { 'True' } else { 'False' }).str() + ' ' + (bs.len).str() + ' ' + (if bs[0] {
		'True'
	} else {
		'False'
	}).str() + ' ' + (if bs[bs.len - 1] { 'True' } else { 'False' }).str())
	mut grid := [[1], [2, 3], [4]]
	row := py2v_list_pop1[[]int](mut grid, 0)
	println('${row} ${grid}')
}

fn any_forms(mut items []Any) {
	popped := [py2v_list_pop1[Any](mut items, 0), items.pop(), py2v_list_pop1[Any](mut items, -2)]
	println('${pyrt.str(pyrt.box(popped))} ${pyrt.str(pyrt.box(items))}')
	head := py2v_list_pop1[Any](mut items, 0)
	println('${pyrt.str(head)} ${pyrt.str(pyrt.box(items))}')
}

fn shared_forms() {
	mut a := pyrt.list_ref[int]([1, 2, 3, 4, 5])
	mut b := a
	x := py2v_list_pop1[int](mut a.items, 0)
	y := py2v_list_pop1[int](mut b.items, -1)
	z := py2v_list_pop1[int](mut a.items, 1)
	println('${x} ${y} ${z} ${a.items.str()} ${b.items.str()}')
}

fn py2v_list_pop1[T](mut items []T, index int) T {
	position := if index < 0 { items.len + index } else { index }
	if position < 0 || position >= items.len {
		message := if items.len == 0 { 'pop from empty list' } else { 'pop index out of range' }
		flush_stdout()
		eprintln('IndexError: ' + message)
		exit(1)
	}
	value := items[position]
	items.delete(position)
	return value
}

fn py2v_float_text1[T](value T) string {
	$if T is $float {
		scientific := strconv.f64_to_str(f64(value), 16)
		marker := scientific.index('e') or { return scientific.trim_left('+') }
		exponent := scientific[marker + 1..].int()
		if exponent < -4 || exponent >= 16 {
			return scientific
		}
		sign := if scientific.starts_with('-') { '-' } else { '' }
		digits := scientific[sign.len..marker].replace('.', '')
		point := exponent + 1
		if point <= 0 {
			return sign + '0.' + '0'.repeat(-point) + digits
		}
		if point >= digits.len {
			return sign + digits + '0'.repeat(point - digits.len) + '.0'
		}
		return sign + digits[..point] + '.' + digits[point..]
	} $else {
		return value.str()
	}
}

fn main() {
	int_forms()
	println(str_forms(mut ['a', 'b', 'c', 'd']))
	other_forms()
	any_forms(mut [pyrt.box(1), pyrt.box('two'), pyrt.box(pyrt.to_float(pyrt.box(3.0))), pyrt.none_,
		pyrt.box(5)])
	shared_forms()
}
