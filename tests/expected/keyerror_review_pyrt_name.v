module main

fn f(pyrt int, m map[string]int) int {
	return pyrt + m['a']
}

fn g() int {
	pyrt := 9
	e := map[string]int{
		'a': 3
	}
	return pyrt + e['a']
}

fn main() {
	pyrt := 23
	d := map[string]int{
		'a': 3
	}
	println(pyrt.str() + ' ' + (d['a']).str())
	println(f(9, map[string]int{
		'a': 3
	}))
	println(g())
}
