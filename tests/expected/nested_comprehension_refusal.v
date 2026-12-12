module main

pub struct Log {
pub mut:
	seen []int
}

fn (mut self Log) init() {
	self.seen = []int{}
}

fn (mut self Log) note(v_ int) int {
	self.seen << v_
	return v_
}

pub fn py2v_new_log() Log {
	mut py2v_instance := Log{}
	py2v_instance.init()
	return py2v_instance
}

fn main() {
	xs := [1, 2]
	mut log := py2v_new_log()
	println([
		(py2v_unsupported_nested_comprehension('an enclosed comprehension reads this loop name, which needs one loop over an array, an element of a known type and no call changing a captured value or returning an error')).str(),
		(log.seen).str(),
	].join(' '))
}
