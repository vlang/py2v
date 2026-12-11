module main

import pyrt

type Any = pyrt.Value

pub struct Engine {
pub mut:
	power int
}

fn (mut self Engine) init(power int) {
	self.power = power
}

pub fn py2v_new_engine(power int) Engine {
	mut py2v_instance := Engine{}
	py2v_instance.init(power)
	return py2v_instance
}

pub struct Car {
pub mut:
	engine         Any
	py2v_identity1 []u8 = [u8(0)]
}

pub fn (a Car) py2v_equal1(b Car) bool {
	return a.py2v_identity1.data == b.py2v_identity1.data
}

pub fn (a Car) == (b Car) bool {
	return a.py2v_equal1(b)
}

fn (mut self Car) init() {
	self.engine = none
}

fn (mut self Car) fit(power int) {
	self.engine = py2v_new_engine(power)
}

fn main() {
	mut car := py2v_unsupported_init_car_unknown_field_type_engine_1()
	println(if car.engine == none { 'True' } else { 'False' })
	car.fit(5)
	mut engine := car.engine
	engine.power = 9
	println((car.engine.power).str() + ' ' + (if engine == car.engine { 'True' } else { 'False' }).str())
}
