module main

// Python's itertools functions as plain V loops. The frontend marks a call with
// `__py2v__.itertools_<function>:<item kind>` only where it is the itertools function
// and its loop is written in the form translated here.

const itertools_api = '__py2v__.itertools_'

// visit_itertools_call writes the iterable of a marked call.
fn (mut t VTranspiler) visit_itertools_call(_ Call) string {
	// visit_for writes the counting loop; the frontend marks no other `count`.
	return 'py2v_unsupported_itertools_count()'
}

// itertools_item_type is the V type of the values a marked call yields.
fn (mut t VTranspiler) itertools_item_type(node Call) string {
	return node.api.all_after(':')
}

// itertools_count_header opens `for n in count(start, step)` as V's counting loop. The
// counter is the loop name, which the frontend allows nothing else to assign. A start
// whose size is not known grows through the checked addition.
fn (mut t VTranspiler) itertools_count_header(node For, target string, before map[string]string, mut buf []string) {
	call := node.iter as Call
	start := if call.args.len > 0 { t.visit_for_iter(call.args[0], before) } else { '0' }
	step := if call.args.len > 1 { literal_signed_integer(call.args[1]) or { 1 } } else { 1 }
	counter := if target == '_' || target.starts_with('py2v_ident_') {
		t.new_tmp('count_item')
	} else {
		target
	}
	mut known := call.args.len == 0
	if call.args.len > 0 {
		first := call.args[0]
		if value := literal_signed_integer(first) {
			known = value > -(i64(1) << 62) && value < i64(1) << 62
		} else if first is Call && first.func is Name && first.func.id == 'len' {
			known = t.native_integer_bounds(first).low == 0
		}
	}
	next := if !known || step <= -(i64(1) << 32) || step >= i64(1) << 32 {
		'${counter} = ${t.checked_integer('add', [counter, step.str()], call.loc)}'
	} else if step == 1 {
		'${counter}++'
	} else if step < 0 {
		'${counter} -= ${-step}'
	} else {
		'${counter} += ${step}'
	}
	buf << 'for ${counter} := ${start}; ; ${next} {'
	if counter != target && target != '_' {
		buf << '\t${target} := ${counter}'
	}
}
