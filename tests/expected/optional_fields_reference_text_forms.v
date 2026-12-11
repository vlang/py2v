module main

pub struct Node {
pub mut:
	value int
	next  ?&Node
}

fn (mut self Node) init(value int) {
	self.value = value
	self.next = none
}

fn (self &Node) str() string {
	return 'S'
}

fn (self &Node) py2v_dunder_repr() string {
	return 'N(${self.value})'
}

fn (self &Node) talk() {
	println(self.str())
}

pub fn py2v_new_node(value int) &Node {
	mut py2v_instance := &Node{}
	py2v_instance.init(value)
	return py2v_instance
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

fn main() {
	a := py2v_new_node(1)
	a.talk()
	println('[' + [a].map(it.py2v_dunder_repr()).join(', ') + ']')
	println('(' + [a].map(it.py2v_dunder_repr()).join(', ') + ',)')
	nodes := [a]
	println('[' + nodes.map(it.py2v_dunder_repr()).join(', ') + ']')
	println('${py2v_optional_repr1(a).lfill(` `, 10)}|')
	println('${py2v_optional_repr1(a).rfill(` `, 10)}|')
	println('${py2v_optional_repr1(a).limit(2).lfill(` `, 10)}|')
	println('${py2v_optional_repr1(a).limit(3).lfill(` `, 2)}|${py2v_optional_repr1(a).limit(1).lfill(` `, 5)}')
}
