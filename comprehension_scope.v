module main

// container_mutators are the list, dict and set methods that change their receiver.
const container_mutators = ['append', 'extend', 'insert', 'pop', 'remove', 'clear', 'sort', 'reverse',
	'add', 'discard', 'update', 'setdefault', 'popitem', 'difference_update', 'intersection_update',
	'symmetric_difference_update']!

// receiver_root is the name an attribute or subscript chain starts from, or ''.
fn receiver_root(expr Expr) string {
	return match expr {
		Name { expr.id }
		Attribute { receiver_root(*expr.value) }
		Subscript { receiver_root(*expr.value) }
		else { '' }
	}
}

// effect_calls reports whether one of `exprs`, enclosed comprehensions included, calls a
// function of the program or a method that changes its receiver. The names such a call
// may change go to `changed`: the receiver of a container method that changes it or of a
// method of the program declared `mut self`, and an argument a function takes as `mut`.
// An empty entry marks an effect the callback cannot preserve.
fn (t &VTranspiler) effect_calls(exprs []Expr, mut changed []string) bool {
	mut found := false
	for expr in exprs {
		if expr is Call && expr.propagate {
			changed << ''
			found = true
		}
		if expr is Call && expr.func is Attribute {
			method := expr.func.attr
			if method in container_mutators
				|| t.mut_receiver_methods.keys().any(it.ends_with('_${method}')) {
				changed << receiver_root(*expr.func.value)
				found = true
			}
			found = found || t.func_return_types.keys().any(it.ends_with('.${method}'))
		} else if expr is Call && expr.func is Name && expr.func.id in t.module_functions {
			for i in t.mut_param_indices[expr.func.id] or { []int{} } {
				changed << receiver_root(expr.args[i] or { continue })
			}
			found = true
		}
		mut children := condition_walrus_children(expr)
		if generators, parts := comp_parts(expr) {
			children = parts.clone()
			for gen in generators {
				children << *gen.iter
				children << gen.ifs
			}
		}
		mut effects := 0
		for child in children {
			if t.effect_calls([child], mut changed) {
				effects++
			}
		}
		if (effects > 0 && expr is Subscript) || (effects > 1 && (expr is Call || expr is BinOp
			|| expr is Compare || expr is List || expr is Tuple || expr is Dict)) {
			changed << ''
		}
		found = effects > 0 || found
	}
	return found
}

// nested_comprehension_refusal stops a comprehension whose loop name an enclosed one
// reads where no closure can name the item with a type V would not convert, or where the
// closure would change a value it captures, which V gives it as a copy, or return an error.
fn (mut t VTranspiler) nested_comprehension_refusal() string {
	return t.unsupported_site('nested_comprehension',
		'an enclosed comprehension reads this loop name, which needs one loop over an array, an element of a known type and no call changing a captured value or returning an error',
		'')
}

// comprehension_item_type is the V type of the items of the loop `gen`, or '' where its
// iterable is not an array of a known type. Require native int for integer parameters
// because V can implicitly convert between integer widths at the callback boundary.
fn (mut t VTranspiler) comprehension_item_type(gen Comprehension) string {
	mut typ := t.infer_expr_type(gen.iter)
	if typ == '' && gen.iter is Call && gen.iter.func is Name && gen.iter.func.id == 'range'
		&& 'range' !in t.module_functions && !t.is_bound_in_scope('range') {
		typ = '[]int'
	}
	if typ == '' && gen.target is Name {
		typ = match gen.target.v_annotation or { '' } {
			'int', 'bool', 'string' { '[]' + (gen.target.v_annotation or { '' }) }
			'float' { '[]f64' }
			else { '' }
		}
	}
	item := if typ.starts_with('[]') { typ[2..] } else { '' }
	if item in ['i8', 'i16', 'i32', 'i64', 'u8', 'u16', 'u32', 'u64', 'rune', 'isize', 'usize']
		|| (item == 'int' && t.has_u64_bits(gen.iter)) {
		return ''
	}
	return item
}

// closure_value_type is the result an element closure declares, or '' where it is not
// proven. V rejects a returned value of another type, except that it converts an integer
// to a declared int or float and a variant to its sum type or option: a scalar is declared
// from the frontend's type, a float only for a value Python computes as a float, and no
// sum type or option. An enclosed list or set comprehension is an array of its element,
// and V converts no array, map or reference.
fn (mut t VTranspiler) closure_value_type(elt Expr, in_array bool) string {
	if elt is Subscript && elt.slice is Slice {
		return t.closure_value_type(*elt.value, in_array)
	}
	if elt is Tuple && elt.elts.len > 0 {
		item := t.closure_value_type(elt.elts[0], true)
		return if item != '' && elt.elts.all(t.closure_value_type(it, true) == item) {
			'[]' + item
		} else {
			''
		}
	}
	if elt is ListComp || elt is SetComp || elt is DictComp {
		generators, parts := comp_parts(elt) or { return '' }
		saved_types := t.var_types.clone()
		defer { t.var_types = saved_types }
		for gen in generators {
			if gen.target is Name {
				t.var_types[gen.target.id] = t.comprehension_item_type(gen)
			}
		}
		if elt is DictComp {
			key := t.closure_value_type(parts[0], true)
			value := t.closure_value_type(parts[1], false)
			return if key in ['string', 'int'] && value != '' { 'map[${key}]${value}' } else { '' }
		}
		inner := t.closure_value_type(parts[0], true)
		return if inner == '' { '' } else { '[]' + inner }
	}
	annotation := get_expr_annotation(elt)
	typ := match true {
		t.has_u64_bits(elt) { 'u64' }
		annotation in ['int', 'bool', 'string'] { annotation }
		annotation == 'float' { 'f64' }
		else { t.infer_expr_type(elt) }
	}
	if (in_array && typ != 'f64') || typ in ['int', 'bool', 'string'] || typ.starts_with('[]')
		|| typ.starts_with('map[') || typ.starts_with('&pyrt.ListRef[') {
		return typ
	}
	float := typ == 'f64' && python_number_kind(t, elt, t.sum_list_kinds) == 'float'
	return if float { typ } else { '' }
}

fn (mut t VTranspiler) item_closure(target string, item_type string, parts []Expr, mode string) ?string {
	t.nested_comprehension_depth++
	defer { t.nested_comprehension_depth-- }
	saved_types := t.var_types.clone()
	saved_renames := t.renamed_idents.clone()
	saved_scope := t.scope_idents.clone()
	defer {
		t.var_types = saved_types
		t.renamed_idents = saved_renames
		t.scope_idents = saved_scope
	}
	t.var_types[target] = item_type
	result_type := if mode == 'map' { t.closure_value_type(parts[0], false) } else { 'bool' }
	if result_type == '' {
		return none
	}
	mut captures := []string{}
	for part in parts {
		t.map_comprehension_captures(part, [target], mut captures)
	}
	mut changed := []string{}
	t.effect_calls(parts, mut changed)
	if changed.any(it != 'self' || !t.mut_receiver) {
		return none
	}
	captures = captures.map(if it == 'self' && t.mut_receiver { 'mut self' } else { it })
	capture := if captures.len > 0 { ' [${captures.join(', ')}]' } else { '' }
	item := t.new_tmp('comp_item')
	t.renamed_idents[target] = item
	t.scope_idents[item] = target
	mut texts := parts.map(t.visit_expr(it))
	if mode in ['all', 'any'] {
		value := parts.last()
		last := texts.pop()
		truth := if is_bool_test(value) || t.infer_expr_type(value) == 'bool' {
			last
		} else {
			'${t.runtime_helper('truth')}(${last})'
		}
		values := t.new_tmp('comp_values')
		all := mode == 'all'
		test := if all { '!(${truth})' } else { truth }
		mut body := 'for ${item} in ${values} {\n'
		for guard in texts {
			body += '\t\tif !(${guard}) { continue }\n'
		}
		body += '\t\tif ${test} { return ${!all} }\n\t}\n\treturn ${all}'
		return 'fn${capture} (${values} []${item_type}) bool {\n\t${body}\n}'
	}
	body := join_conditions(texts, '&&')
	return 'fn${capture} (${item} ${item_type}) ${result_type} {\n\treturn ${body}\n}'
}
