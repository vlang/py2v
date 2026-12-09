module main

import pyrt
import strconv

pub struct Node {
pub mut:
	minn     int
	maxx     int
	map_left []int
	left     ?&Node
	right    ?&Node
}

fn (mut self Node) init(length int) {
	self.minn = -1
	self.maxx = -1
	self.map_left = [-1].repeat(length)
	self.left = none
	self.right = none
}

fn (self &Node) py2v_dunder_repr() string {
	return 'Node(min_value=${self.minn} max_value=${self.maxx})'
}

fn (self &Node) str() string {
	return self.py2v_dunder_repr()
}

pub fn py2v_new_node(length int) &Node {
	mut py2v_instance := &Node{}
	py2v_instance.init(length)
	return py2v_instance
}

pub struct Token {
pub mut:
	offset    int
	length    int
	indicator string
}

fn (self Token) py2v_dunder_repr() string {
	return '(${self.offset}, ${self.length}, ${self.indicator})'
}

fn (self Token) str() string {
	return self.py2v_dunder_repr()
}

pub struct Both {
pub mut:
	n int
}

fn (mut self Both) init(n int) {
	self.n = n
}

fn (self Both) py2v_dunder_repr() string {
	return 'Both(${self.n})'
}

fn (self Both) str() string {
	return 'both ${self.n}'
}

pub fn py2v_new_both(n int) Both {
	mut py2v_instance := Both{}
	py2v_instance.init(n)
	return py2v_instance
}

pub struct Station {
pub mut:
	gas_quantity int
	cost         int
}

fn (self Station) str() string {
	return 'Station(gas_quantity=${self.gas_quantity}, cost=${self.cost})'
}

pub struct Result {
pub mut:
	name  string
	value f64
}

fn (self Result) str() string {
	return 'Result(name=${pyrt.repr(pyrt.box(self.name))}, value=${py2v_float_text1(self.value)})'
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
	mut node := py2v_new_node(27)
	println(node.py2v_dunder_repr())
	println(if node.py2v_dunder_repr() == node.str() { 'True' } else { 'False' })
	node.minn = 2
	println('${node.py2v_dunder_repr()} ${node.maxx}')
	token := Token{
		offset:    1
		length:    2
		indicator: 'c'
	}
	println((token.py2v_dunder_repr()).str() + ' ' + (token.str()).str() + ' ' + ([Token{
		offset:    3
		length:    4
		indicator: 'd'
	}]).str())
	println('${py2v_new_both(3).py2v_dunder_repr()} ${py2v_new_both(3)}')
	println(((Station{
		gas_quantity: 5
		cost:         2
	}).str()).str() + ' ' + ((Station{
		gas_quantity: 5
		cost:         2
	}).str().len_utf8()).str())
	println(((Result{
		name:  'power'
		value: 6.0
	}).str()).str() + ' ' + ((Result{
		name:  'half'
		value: f64(1) / 2
	}).str()).str())
	mut made := Station{
		gas_quantity: 4
		cost:         4
	}
	made.cost += 1
	println(('<${made.str()}>').str() + ' ' + (if made.str() == made.str() {
		'True'
	} else {
		'False'
	}).str())
}
