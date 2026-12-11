module main

pub struct Bare {
pub mut:
	key   int
	other ?&Bare
}

fn (mut self Bare) init(key int) {
	self.key = key
	self.other = none
}

pub fn py2v_new_bare(key int) &Bare {
	mut py2v_instance := &Bare{}
	py2v_instance.init(key)
	return py2v_instance
}

pub struct Labeled {
pub mut:
	label string
	next  ?&Labeled
}

fn (mut self Labeled) init(label string) {
	self.label = label
	self.next = none
}

fn (self &Labeled) py2v_dunder_repr() string {
	return 'Labeled(${self.label})'
}

fn (self Labeled) str() string {
	panic('py2v_unsupported_class_repr_conversion: __repr__ formats a value without the conversion or format spec it asks for')
}

pub fn py2v_new_labeled(label string) &Labeled {
	mut py2v_instance := &Labeled{}
	py2v_instance.init(label)
	return py2v_instance
}

fn main() {
	bare := py2v_new_bare(1)
	println((bare.key).str() + ' ' + (py2v_unsupported_optional_default_object_text('Python default object text requires an identity-based repr')).str())
	labeled := py2v_new_labeled('a')
	println((labeled.label).str() + ' ' + (py2v_unsupported_class_repr_conversion('__repr__ formats a value without the conversion or format spec it asks for')).str() + ' ' + (py2v_unsupported_class_repr_conversion('__repr__ formats a value without the conversion or format spec it asks for')).str())
}
