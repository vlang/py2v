module main

pub struct Bag {
pub mut:
	size  int
	inner ?&Bag
}

fn (mut self Bag) init(size int) {
	self.size = size
	self.inner = none
}

fn (self &Bag) len() int {
	return self.size
}

pub fn py2v_new_bag(size int) &Bag {
	mut py2v_instance := &Bag{}
	py2v_instance.init(size)
	return py2v_instance
}

pub struct Flag {
pub mut:
	on    bool
	other ?&Flag
}

fn (mut self Flag) init(on bool) {
	self.on = on
	self.other = none
}

fn (self &Flag) to_bool() bool {
	return self.on
}

pub fn py2v_new_flag(on bool) &Flag {
	mut py2v_instance := &Flag{}
	py2v_instance.init(on)
	return py2v_instance
}

fn bag_state(bag ?&Bag) string {
	return if bag { 'full' } else { 'empty' }
}

fn flag_state(flag ?&Flag) string {
	if !flag {
		return 'off'
	}
	return 'on'
}

fn make_bag(size int) ?&Bag {
	return if size >= 0 { py2v_new_bag(size) } else { none }
}

fn main_func() {
	println('${bag_state(py2v_new_bag(0))} ${bag_state(py2v_new_bag(2))} ${bag_state(none)}')
	println('${flag_state(py2v_new_flag(false))} ${flag_state(py2v_new_flag(true))} ${flag_state(none)}')
	mut bag := py2v_new_bag(1)
	bag.inner = py2v_new_bag(0)
	println('${if bag.inner { 'inner' } else { 'no inner' }} ${if make_bag(0) {
		'made'
	} else {
		'not made'
	}}')
	chosen := make_bag(3) && make_bag(0)
	println('${(bag.inner || py2v_new_bag(5)).size} ${if chosen == none { 'none' } else { 'bag' }}')
}

fn main() {
	main_func()
}
