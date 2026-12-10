module main

pub struct Animal {
pub mut:
	name  string
	legs  int
	sound string
}

fn (mut self Animal) init(name string, legs int) {
	self.name = name
	self.legs = legs * 1
	self.sound = name + '!'
}

fn (self Animal) speak() string {
	return self.name + ' says ' + self.sound
}

pub fn py2v_new_animal(name string, legs int) Animal {
	mut py2v_instance := Animal{}
	py2v_instance.init(name, legs)
	return py2v_instance
}

pub struct Dog {
	Animal
}

fn (self Dog) speak() string {
	return self.name + ' barks'
}

pub fn py2v_new_dog(name string, legs int) Dog {
	mut py2v_instance := Dog{}
	py2v_instance.init(name, legs)
	return py2v_instance
}

pub struct Puppy {
	Dog
}

fn (self Puppy) age() int {
	return self.legs - 3
}

pub fn py2v_new_puppy(name string, legs int) Puppy {
	mut py2v_instance := Puppy{}
	py2v_instance.init(name, legs)
	return py2v_instance
}

pub struct Cat {
	Animal
}

pub fn py2v_new_cat(name string, legs int) Cat {
	mut py2v_instance := Cat{}
	py2v_instance.init(name, legs)
	return py2v_instance
}

pub struct Bird {
	Animal
}

fn (mut self Bird) init(name string) {
	self.Animal.init(name, 2)
}

pub fn py2v_new_bird(name string) Bird {
	mut py2v_instance := Bird{}
	py2v_instance.init(name)
	return py2v_instance
}

pub struct Hooked {
pub mut:
	n int
}

fn (mut self Hooked) init(n int) {
	self.n = self.double(n)
}

fn (self Hooked) double(n int) int {
	return py2v_integer_mul1(n, 2, 'inherited_init.py:35', 'multiplication')
}

pub fn py2v_new_hooked(n int) Hooked {
	mut py2v_instance := Hooked{}
	py2v_instance.init(n)
	return py2v_instance
}

pub struct Kept {
	Hooked
}

pub fn py2v_new_kept(n int) Kept {
	mut py2v_instance := Kept{}
	py2v_instance.init(n)
	return py2v_instance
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

fn main() {
	d := py2v_new_dog('rex', 4)
	p := py2v_new_puppy('bit', 5)
	c := py2v_new_cat('tom', 3)
	b := py2v_new_bird('tweety')
	println('${d.speak()} ${d.legs} ${d.sound}')
	println('${p.speak()} ${p.age()} ${c.speak()} ${c.legs} ${b.legs}')
	println('${py2v_new_hooked(5).n} ${py2v_new_kept(4).n}')
}
