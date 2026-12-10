module main

pub struct Node {
pub mut:
	data int
	next ?&Node
}

fn (mut self Node) init(data int) {
	self.data = data
	self.next = none
}

fn (self &Node) py2v_dunder_repr() string {
	return 'Node(${self.data})'
}

fn (self &Node) str() string {
	return self.py2v_dunder_repr()
}

pub fn py2v_new_node(data int) &Node {
	mut py2v_instance := &Node{}
	py2v_instance.init(data)
	return py2v_instance
}

pub struct Box {
pub mut:
	head  ?&Node
	spare ?&Node
}

fn (mut self Box) init() {
	self.head = none
	self.spare = py2v_new_node(99)
}

fn (self Box) pick() ?&Node {
	return if py2v_absent1(self.head) { self.spare } else { self.head }
}

fn (self Box) after() ?&Node {
	return if py2v_absent1(self.head) { self.head } else { py2v_some1(self.head, 'next').next }
}

pub fn py2v_new_box() Box {
	mut py2v_instance := Box{}
	py2v_instance.init()
	return py2v_instance
}

fn make(n int) ?&Node {
	if n <= 0 {
		return none
	}
	mut node := py2v_new_node(n)
	node.next = py2v_new_node(py2v_integer_mul1(n, 10, 'truth_optional_object_choice.py:17', 'multiplication'))
	return node
}

fn show(node ?&Node) string {
	return if node != none { (node.data).str() } else { '-' }
}

fn yes(flag bool) string {
	return if flag { 'yes' } else { 'no' }
}

fn walk(start ?&Node, fallback ?&Node) []int {
	mut out := []int{}
	mut node := ?&Node(none)
	node = if start == none { fallback } else { start }
	for node != none {
		out << node.data
		node = node.next
	}
	return out
}

fn main_func() {
	a := make(1)
	b := make(0)
	println('${show(if a == none { b } else { a })} ${show(if b == none { a } else { b })} ${show(if b == none {
		b
	} else {
		b
	})} ${show(if b == none { make(7) } else { b })} ${show(if b != none {
		b
	} else {
		py2v_new_node(8)
	})}')
	println('${show(if a == none { a } else { py2v_some1(a, 'next').next })} ${show(if b == none {
		b
	} else {
		py2v_some1(b, 'next').next
	})} ${show(if a == none { a } else { b })} ${show(if a == none { a } else { py2v_new_node(5) })}')
	println((py2v_optional_text1(if a == none { b } else { a })).str() + ' ' + (py2v_optional_text1(if b == none {
		b
	} else {
		b
	})).str())
	println('${py2v_optional_text1(if b == none { a } else { b })} ${py2v_optional_text1(if b == none {
		a
	} else {
		b
	})} ${py2v_optional_repr1(if b == none { b } else { b })}')
	items := [if a == none { b } else { a }, if b == none { b } else { b },
		if b == none { b } else { a }]
	println(py2v_optional_text1(items))
	println(items.filter(it != none).map(it).len)
	mut box := py2v_new_box()
	println('${show(box.pick())} ${show(box.after())}')
	box.head = make(3)
	println('${show(box.pick())} ${show(box.after())} ${walk(b, a)} ${walk(if a != none {
		a.next
	} else {
		none
	}, b)}')
	picked := if b == none { a } else { b }
	println('${yes(py2v_same1(picked, a))} ${yes(py2v_same1(picked, b))} ${yes(py2v_same1(picked, a))} ${yes(!py2v_same1(picked, a))}')
	println('${yes(py2v_same1(if b == none { a } else { b }, a))} ${yes(py2v_same1(if b == none {
		make(1)
	} else {
		b
	}, a))}')
	println('${yes(py2v_absent1(if a == none { a } else { py2v_some1(a, 'next').next }))} ${yes(py2v_absent1(if b == none {
		b
	} else {
		py2v_some1(b, 'next').next
	}))} ${py2v_some1(if a == none { b } else { a }, 'data').data}')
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

fn py2v_absent1[T](value ?&T) bool {
	return value == none
}

fn py2v_some1[T](value ?&T, attr string) &T {
	return value or {
		flush_stdout()
		eprintln("AttributeError: 'NoneType' object has no attribute '${attr}'")
		exit(1)
	}
}

fn py2v_optional_text1[T](value T) string {
	$if T is $option {
		return if v := value { py2v_optional_text1(v) } else { 'None' }
	} $else $if T is $pointer {
		return py2v_optional_text1(*value)
	} $else $if T is $array {
		mut items := []string{cap: value.len}
		for item in value {
			items << py2v_optional_repr1(item)
		}
		return '[' + items.join(', ') + ']'
	} $else $if T is $map {
		mut items := []string{cap: value.len}
		for key, item in value {
			items << py2v_optional_repr1(key) + ': ' + py2v_optional_repr1(item)
		}
		return '{' + items.join(', ') + '}'
	} $else $if T is bool {
		return if value { 'True' } else { 'False' }
	} $else $if T is $float {
		return py2v_float_text1(value)
	} $else $if T is string {
		return value
	} $else {
		$for method in T.methods {
			$if method.name == 'str' {
				return value.str()
			}
		}
		$for method in T.methods {
			$if method.name == 'py2v_dunder_repr' {
				return value.py2v_dunder_repr()
			}
		}
		$if T is $struct {
			flush_stdout()
			eprintln('py2v unsupported: default Python object representation requires runtime identity')
			exit(1)
		}
		return value.str()
	}
}

fn py2v_optional_repr1[T](value T) string {
	$if T is $option {
		return if v := value { py2v_optional_repr1(v) } else { 'None' }
	} $else $if T is $pointer {
		return py2v_optional_repr1(*value)
	} $else $if T is $array {
		mut items := []string{cap: value.len}
		for item in value {
			items << py2v_optional_repr1(item)
		}
		return '[' + items.join(', ') + ']'
	} $else $if T is $map {
		mut items := []string{cap: value.len}
		for key, item in value {
			items << py2v_optional_repr1(key) + ': ' + py2v_optional_repr1(item)
		}
		return '{' + items.join(', ') + '}'
	} $else $if T is bool {
		return if value { 'True' } else { 'False' }
	} $else $if T is $float {
		return py2v_float_text1(value)
	} $else $if T is string {
		return py2v_quoted_text1(value)
	} $else {
		$for method in T.methods {
			$if method.name == 'py2v_dunder_repr' {
				return value.py2v_dunder_repr()
			}
		}
		$if T is $struct {
			flush_stdout()
			eprintln('py2v unsupported: default Python object representation requires runtime identity')
			exit(1)
		}
		return value.str()
	}
}

fn py2v_same1[T](a ?&T, b ?&T) bool {
	x := a or { return b == none }
	y := b or { return false }
	return voidptr(x) == voidptr(y)
}

fn main() {
	main_func()
}
