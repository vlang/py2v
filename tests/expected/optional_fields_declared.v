module main

pub struct Item {
pub mut:
	val  int
	next ?&Item = none
}

pub struct Link {
pub mut:
	next ?&Link = none
	name string
}

fn (mut self Link) init(name string) {
	self.name = name
}

pub fn py2v_new_link(name string) &Link {
	mut py2v_instance := &Link{}
	py2v_instance.init(name)
	return py2v_instance
}

fn find(head ?&Item, val int) ?&Item {
	mut node := ?&Item(none)
	node = head
	for node != none {
		if node.val == val {
			return node
		}
		node = node.next
	}
	return none
}

fn last_name(py2v_link_in1 ?&Link) string {
	mut link := py2v_link_in1
	if link == none {
		return 'nothing'
	}
	for py2v_some1(link, 'next').next != none {
		link = py2v_some1(link, 'next').next
	}
	return py2v_some1(link, 'name').name
}

fn pick(first ?&Link, second &Link) &Link {
	return if first != none { first } else { second }
}

fn weigh(item &Item) int {
	return py2v_integer_mul1(item.val, 2, 'optional_fields_declared.py:41', 'multiplication')
}

fn third(head &Item) int {
	if head.next != none {
		if head.next.next != none {
			return weigh(head.next.next)
		}
	}
	return -1
}

fn main_func() {
	mut tail := &Item{
		val: 3
	}
	head := &Item{
		val:  1
		next: &Item{
			val:  2
			next: tail
		}
	}
	hit := find(head, 3)
	miss := find(head, 9)
	println((if py2v_same1(hit, tail) { 'True' } else { 'False' }).str() + ' ' + (if py2v_same1(hit, head) {
		'True'
	} else {
		'False'
	}).str() + ' ' + (if hit == none { 'True' } else { 'False' }).str() + ' ' + (if miss == none {
		'True'
	} else {
		'False'
	}).str() + ' ' + (if miss != none { 'True' } else { 'False' }).str())
	if hit != none {
		println((hit.val).str() + ' ' + (py2v_some1(py2v_some1(head.next, 'next').next, 'val').val).str() + ' ' + (if py2v_some1(py2v_some1(head.next, 'next').next, 'next').next == none {
			'True'
		} else {
			'False'
		}).str())
	}
	if !(miss != none) {
		println('miss')
	}
	println((third(head)).str() + ' ' + (third(tail)).str() + ' ' + (third(&Item{
		val:  5
		next: &Item{
			val: 6
		}
	})).str())
	mut slots := []?&Item{}
	slots << none
	slots << head
	slots << none
	slots << tail
	for slot in slots {
		if slot == none {
			println('empty')
		} else {
			println(py2v_some1(slot, 'val').val)
		}
	}
	println((if py2v_same1(slots[1], head) { 'True' } else { 'False' }).str() + ' ' + (if slots[0] == none {
		'True'
	} else {
		'False'
	}).str() + ' ' + (py2v_some1(slots[3], 'val').val).str())
	mut x := ?&Item(none)
	println(if x == none { 'True' } else { 'False' })
	x = &Item{
		val: 1
	}
	println((if x == none { 'True' } else { 'False' }).str() + ' ' + (py2v_some1(x, 'val').val).str() + ' ' + (if py2v_some1(x, 'next').next == none {
		'True'
	} else {
		'False'
	}).str())
	py2v_some1(x, 'next').next = tail
	tail.val = 30
	println((py2v_some1(py2v_some1(x, 'next').next, 'val').val).str() + ' ' + (if py2v_same1(py2v_some1(x, 'next').next, tail) {
		'True'
	} else {
		'False'
	}).str())
	mut a := py2v_new_link('a')
	mut b := py2v_new_link('b')
	println((if a.next == none { 'True' } else { 'False' }).str() + ' ' + (last_name(a)).str() + ' ' + (last_name(none)).str())
	a.next = b
	println((py2v_some1(a.next, 'name').name).str() + ' ' + (last_name(a)).str() + ' ' + (if py2v_same1(a.next, b) {
		'True'
	} else {
		'False'
	}).str() + ' ' + (if py2v_same1(a.next, a) { 'True' } else { 'False' }).str())
	b.next = py2v_new_link('c')
	println((py2v_some1(py2v_some1(a.next, 'next').next, 'name').name).str() + ' ' + (last_name(a)).str() + ' ' + (last_name(b.next)).str() + ' ' + (if py2v_some1(b.next, 'next').next == none {
		'True'
	} else {
		'False'
	}).str())
	println((pick(none, b).name).str() + ' ' + (pick(a, b).name).str() + ' ' + (pick(a.next, a).name).str() + ' ' + (pick(py2v_some1(b.next, 'next').next, a).name).str())
}

fn py2v_some1[T](value ?&T, attr string) &T {
	return value or {
		flush_stdout()
		eprintln("AttributeError: 'NoneType' object has no attribute '${attr}'")
		exit(1)
	}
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

fn py2v_same1[T](a ?&T, b ?&T) bool {
	x := a or { return b == none }
	y := b or { return false }
	return voidptr(x) == voidptr(y)
}

fn main() {
	main_func()
}
