module main

import pyrt

type Any = pyrt.Value

fn (a Any) + (b Any) Any {
	return pyrt.add(a, b) or { panic(err) }
}

fn (a Any) - (b Any) Any {
	return pyrt.sub(a, b) or { panic(err) }
}

fn (a Any) * (b Any) Any {
	return pyrt.mul(a, b) or { panic(err) }
}

fn (a Any) / (b Any) Any {
	return pyrt.truediv(a, b) or { panic(err) }
}

fn (a Any) % (b Any) Any {
	return pyrt.mod(a, b) or { panic(err) }
}

fn (a Any) < (b Any) bool {
	return pyrt.lt(a, b) or { panic(err) }
}

fn pick(items []Any, index int) int {
	pivot := items[index]
	return pyrt.to_exact_int(pivot)
}

fn largest(row []Any) int {
	mut best := row[1]
	py2v_range_stop1 := int(row.len)
	for position in int(2) .. py2v_range_stop1 {
		if row[position] > best {
			best = row[position]
		}
	}
	return pyrt.to_exact_int(best)
}

fn label(items []Any, index int) string {
	return pyrt.to_str(items[index])
}

fn main() {
	mixed := [pyrt.box(4), pyrt.box('eight'), pyrt.box(15), pyrt.box(23)]
	println(pick(mixed, 2) + 1)
	println(largest([pyrt.box('scores'), pyrt.box(4), pyrt.box(23), pyrt.box(15)].map(Any(it))) - 1)
	println(label(mixed, 1) + '!')
}
