module main

pub struct P_struct {
pub mut:
	x      int
	hidden int = 9
}

fn (self P_struct) str() string {
	return 'P(x=${self.x})'
}

fn main() {
	println(P_struct{
		x: 1
	})
	println(P_struct{
		x:      2
		hidden: 5
	})
}
