module main

// optional_truth is Python's truth of a call that gives None or an int, float, bool, str, list
// or dict (`kind`). The Option is read once, with None as the type's false value:
// `(f() or { 0 }) != 0`.
fn (mut t VTranspiler) optional_truth(value Expr, kind Expr) string {
	typ := t.infer_expr_type(value)
	code := t.visit_expr(value)
	inner := typ.trim_string_left('?')
	if typ.starts_with('?') && !inner.starts_with('?') {
		if is_v_int_type(inner) {
			return '(${code} or { 0 }) != 0'
		}
		if inner.starts_with('[]') || inner.starts_with('map[') {
			return '(${code} or { ${inner}{} }).len > 0'
		}
		match inner {
			'f64' { return '(${code} or { 0.0 }) != 0.0' }
			'bool' { return '${code} or { false }' }
			'string' { return "(${code} or { '' }) != ''" }
			else {}
		}
	}
	if kind is Constant && kind.value is string && kind.value == 'str' {
		// text the V type does not show as an Option: the runtime's test takes both
		t.add_using('pyrt')
		return 'pyrt.has_text(${code})'
	}
	return t.unsupported_site('optional_truth', 'the truth of ${typ} needs its None test', '')
}
