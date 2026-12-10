module main

pub struct Holder {
pub mut:
	value string
}

fn (mut self Holder) init() {
	self.value = 'text'
}

pub fn py2v_new_holder() Holder {
	mut py2v_instance := Holder{}
	py2v_instance.init()
	return py2v_instance
}

fn main() {
	label := 'a'
	alias := label
	println(if label == alias { 'True' } else { 'False' })
	holder := py2v_new_holder()
	println(if holder.value == holder.value { 'True' } else { 'False' })
}
