module main

import math

pub struct Node {
pub mut:
	val  int
	next ?&Node
	left ?&Node
}

fn (mut self Node) init(val int) {
	self.val = val
	self.next = none
	self.left = none
}

pub fn py2v_new_node(val int) &Node {
	mut py2v_instance := &Node{}
	py2v_instance.init(val)
	return py2v_instance
}

fn weigh(node &Node) int {
	return py2v_integer_mul1(node.val, 10, 'optional_fields_guarded.py:9', 'multiplication')
}

fn grow(mut node &Node) {
	node.left = py2v_new_node(node.val + 1)
}

fn total(mut node &Node) int {
	if node.next != none {
		result := weigh(node.next) + total(mut node.next)
		grow(mut node)
		return result
	}
	return weigh(node)
}

fn drain(mut node &Node) int {
	mut count := 0
	if !py2v_absent1(node.next) {
		for _ in int(0) .. int(2) {
			if node.next != none {
				py2v_old1 := count
				py2v_aug_result4 := py2v_integer_generic_add1(py2v_old1, node.next.val, 'optional_fields_guarded.py:31', |py2v_operand2, py2v_operand3| py2v_operand2 + py2v_operand3)
				count = py2v_aug_result4
			}
			node.next = none
		}
	}
	return count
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

@[inline]
fn py2v_integer_add1(a int, b int, site string, operation string) int {
	max := int(9223372036854775807)
	min := -max - 1
	if (b > 0 && a > max - b) || (b < 0 && a < min - b) { py2v_integer_overflow1(site, operation) }
	return a + b
}

fn py2v_integer_generic_add1[A, B, R](a A, b B, site string, fallback fn (A, B) R) R {
	$if A is $int && B is $int && R is $int {
		$if A is u64 || B is u64 || R is u64 {
			$compile_error('py2v_unsupported_wide_integer: generic arithmetic needs a signed native result')
		} $else {
			value := py2v_integer_add1(int(a), int(b), site, 'addition')
			if value < int(math.minof[R]()) || value > int(math.maxof[R]()) {
				py2v_integer_overflow1(site, 'integer narrowing')
			}
			return R(value)
		}
	} $else {
		return fallback(a, b)
	}
}

fn py2v_some1[T](value ?&T, attr string) &T {
	return value or {
		flush_stdout()
		eprintln("AttributeError: 'NoneType' object has no attribute '${attr}'")
		exit(1)
	}
}

fn main() {
	mut head := py2v_new_node(1)
	head.next = py2v_new_node(2)
	py2v_some1(head.next, 'next').next = py2v_new_node(3)
	println(total(mut head))
	println((py2v_some1(head.left, 'val').val).str() + ' ' + (py2v_some1(py2v_some1(head.next, 'left').left, 'val').val).str())
	println([(drain(mut head)).str(), (if py2v_absent1(head.next) { 'True' } else { 'False' }).str()].join(' '))
}
