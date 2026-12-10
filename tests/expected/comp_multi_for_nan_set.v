module main

fn f(xs []f64, ys []int) {
	mut py2v_comp1 := []f64{}
	for x in xs {
		for y in ys {
			py2v_comp1 << x
		}
	}
	println(py2v_unsupported_float_set_identity('native float arrays cannot preserve repeated Python NaN object identity').len)
}

fn main() {
	f(['nan'.f64(), 'nan'.f64()], [1, 2])
}
