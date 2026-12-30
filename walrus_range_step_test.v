module main

fn test_helpers_indent_and_join_non_empty_zero_alloc_paths() {
	assert indent('a\n\nb', 2, '\t') == '\t\ta\n\n\t\tb'
	assert indent('', 2, '\t') == ''
	assert indent('x', 0, '\t') == 'x'
	assert join_non_empty(['', 'alpha', '', 'beta', ''], ', ') == 'alpha, beta'
	assert join_non_empty(['', ''], ', ') == ''
}

fn test_check_diagnostic_and_summary_presize() {
	d1 := check_diagnostic('mod/a.v:10:4: error: bad call') or { panic('expected diagnostic') }
	assert d1.file == 'mod/a.v'
	assert d1.message == 'bad call'
	d2 := check_diagnostic('builder error: missing import') or { panic('expected diagnostic') }
	assert d2.file == ''
	assert d2.message == 'builder error: missing import'
	results := [
		CheckResult{
			module_name: 'a'
			error_count: 0
		},
		CheckResult{
			module_name: 'b'
			error_count: 2
			first_error: 'bad\tcall\nhere'
		},
	]
	assert check_report(results) == 'a\t0\t\nb\t2\tbad call here'
	assert check_summary(results) == 'check: 2 modules, 1 clean, 1 with errors, 2 errors total, median 2'
}

fn test_walrus_comprehension_preserves_range_step() {
	mut t := new_transpiler()
	target := Expr(Name{
		id: 'x'
	})
	fn_name := Expr(Name{
		id: 'range'
	})
	iter := Expr(Call{
		func: &fn_name
		args: [
			Expr(Constant{
				value: 8
			}),
			Expr(Constant{
				value: 0
			}),
			Expr(UnaryOp{
				op:      USub{}
				operand: &Expr(Constant{
					value: 2
				})
			}),
		]
	})
	y_name := Expr(Name{
		id: 'y'
	})
	cond_val := Expr(NamedExpr{
		target: &y_name
		value:  &Expr(BinOp{
			left:  &target
			op:    Add{}
			right: &Expr(Constant{
				value: 1
			})
		})
	})
	cond := Expr(Compare{
		left:        &cond_val
		ops:         [CmpOp(Gt{})]
		comparators: [Expr(Constant{
			value: 2
		})]
	})
	out := t.visit_generator_exp_impl_walrus(y_name, [
		Comprehension{
			target: &target
			iter:   &iter
			ifs:    [cond]
		},
	])
	assert out.contains('py2v_range_next1('), out
	assert out.contains('if py2v_range_step3 > 0 { x < py2v_range_stop2 } else { x > py2v_range_stop2 }'), out
}
