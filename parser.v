module main

import x.json2
import strconv

// Extract type annotation from v_annotation or inferred_annotation
fn parse_type_annotation(m map[string]json2.Any) ?string {
	// First try v_annotation (string)
	if raw_ann := m['v_annotation'] {
		return ?string(raw_ann.str())
	}
	// Then try inferred_annotation (object with id field)
	if raw_inf := m['inferred_annotation'] {
		inf_map := raw_inf.as_map()
		typ := inf_map['node_type'] or { json2.Any('') }.str()

		// Handle Name annotation (simple types like 'int', 'str')
		if typ == 'Name' {
			if id := inf_map['id'] {
				name := id.str()
				// Map Python types to V types using the v_type_map from types.v
				return ?string(map_type(name))
			}
		}

		// Handle Subscript annotation (generic types like 'List[int]', 'Dict[str, int]')
		if typ == 'Subscript' {
			value_map := (inf_map['value'] or { json2.Any('') }).as_map()
			value_type := (value_map['node_type'] or { json2.Any('') }).str()

			if value_type == 'Name' {
				container := (value_map['id'] or { json2.Any('') }).str()
				// Parse the slice to get the element type
				slice_map := (inf_map['slice'] or { json2.Any('') }).as_map()
				slice_type := (slice_map['node_type'] or { json2.Any('') }).str()

				mut elem_type := 'Any'
				if slice_type == 'Name' {
					elem_name := (slice_map['id'] or { json2.Any('') }).str()
					elem_type = match elem_name {
						'int' { 'int' }
						'float' { 'f64' }
						'str' { 'string' }
						'bool' { 'bool' }
						else { elem_name }
					}
				}

				// Map container types
				return ?string(match container {
					'list', 'List' { '[]${elem_type}' }
					'tuple', 'Tuple' { '[]${elem_type}' }
					'set', 'Set' { '[]${elem_type}' }
					'dict', 'Dict' { 'map[string]${elem_type}' }
					else { '[]${elem_type}' }
				})
			}
		}
	}
	return none
}

// parse_ast parses a JSON AST string into a Module.
pub fn parse_ast(json_str string) !Module {
	decoded := json2.decode[json2.Any](json_str)!
	raw := if deferred := decoded.as_map()['py2v_deferred'] {
		resolve_deferred(decoded, deferred.as_array())
	} else {
		decoded
	}
	mut mod := parse_module(raw.as_map())!
	mut words := map[string]bool{}
	collect_source_words(raw, mut words)
	mod.source_words = words.keys()
	return mod
}

// resolve_deferred puts back the containers the frontend moved out of a deeply nested document
// (`_hoist_deep_nodes` in frontend/ast_dump.py): each `{"py2v_ref": i}` becomes `deferred[i]`.
fn resolve_deferred(node json2.Any, deferred []json2.Any) json2.Any {
	match node {
		map[string]json2.Any {
			if node.len == 1 {
				if ref := node['py2v_ref'] {
					return resolve_deferred(deferred[ref.int()], deferred)
				}
			}
			mut out := map[string]json2.Any{}
			for key, value in node {
				if key != 'py2v_deferred' {
					out[key] = resolve_deferred(value, deferred)
				}
			}
			return out
		}
		[]json2.Any {
			return node.map(resolve_deferred(it, deferred))
		}
		else {
			return node
		}
	}
}

// collect_source_words adds each word of the decoded AST's keys and strings as py2v may emit
// it: lowercased (a parameter `PY2V_IDX1` becomes `py2v_idx1`) and as to_symbol_ident spells
// it for class constants (`_IDX1` and `éIDX1` become `idx1`). Decoded, so that a name the JSON
// escapes (`éIDX1`) is seen as written.
fn collect_source_words(node json2.Any, mut words map[string]bool) {
	match node {
		map[string]json2.Any {
			for key, value in node {
				add_source_words(key, mut words)
				collect_source_words(value, mut words)
			}
		}
		[]json2.Any {
			for value in node {
				collect_source_words(value, mut words)
			}
		}
		string {
			add_source_words(node, mut words)
		}
		else {}
	}
}

// add_source_words adds each word of `text`, a run of ASCII letters, digits and `_`.
fn add_source_words(text string, mut words map[string]bool) {
	mut i := 0
	for i < text.len {
		if !is_word_byte(text[i]) {
			i++
			continue
		}
		start := i
		for i < text.len && is_word_byte(text[i]) {
			i++
		}
		word := text[start..i]
		words[word.to_lower()] = true
		words[to_symbol_ident(word)] = true
	}
}

fn is_word_byte(c u8) bool {
	return c.is_alnum() || c == `_`
}

// Safely read a nested JSON map field.
fn map_field(m map[string]json2.Any, key string) map[string]json2.Any {
	return (m[key] or { json2.Any(map[string]json2.Any{}) }).as_map()
}

// Parse a Module node
fn parse_module(m map[string]json2.Any) !Module {
	mut body := []Stmt{}
	if raw_body := m['body'] {
		for item in raw_body.as_array() {
			if stmt := parse_stmt(item.as_map()) {
				body << stmt
			}
		}
	}
	mut docstring := ?string(none)
	if raw_doc := m['docstring_comment'] {
		s := raw_doc.str()
		if s.len > 0 {
			docstring = s
		}
	}
	mut rebound := map[string]string{}
	if raw := m['rebound_functions'] {
		for item in raw.as_array() {
			pair := item.as_array()
			if pair.len == 2 { rebound[pair[0].str()] = pair[1].str() }
		}
	}
	return Module{
		list_identity_module_errors: (m['list_identity_module_errors'] or { json2.Any([]json2.Any{}) }).as_array().map(it.str())
		body:                        body
		loc:                         parse_location(m)
		docstring_comment:           docstring
		condition_walrus_names:      (m['condition_walrus_names'] or { json2.Any([]json2.Any{}) }).as_array().map(it.str())
		module_consts:               (m['module_consts'] or { json2.Any([]json2.Any{}) }).as_array().map(it.str())
		attribute_names:             (m['attribute_names'] or { json2.Any([]json2.Any{}) }).as_array().map(it.str())
		rebound_functions:           rebound
	}
}

// Parse location from a node map
fn parse_location(m map[string]json2.Any) Location {
	return Location{
		lineno:         m['lineno'] or { json2.Any(0) }.int()
		col_offset:     m['col_offset'] or { json2.Any(0) }.int()
		end_lineno:     m['end_lineno'] or { json2.Any(0) }.int()
		end_col_offset: m['end_col_offset'] or { json2.Any(0) }.int()
		text_shape:     m['text_shape'] or { json2.Any('') }.str()
		bool_text:      m['bool_text'] or { json2.Any('') }.str()
	}
}

// Parse a statement node
fn parse_stmt(m map[string]json2.Any) ?Stmt {
	node_type := m['node_type'] or { return none }.str()
	match node_type {
		'FunctionDef' {
			return Stmt(parse_function_def(m))
		}
		'AsyncFunctionDef' {
			return Stmt(parse_async_function_def(m))
		}
		'ClassDef' {
			return Stmt(parse_class_def(m))
		}
		'Return' {
			return Stmt(parse_return(m))
		}
		'Delete' {
			return Stmt(parse_delete(m))
		}
		'Assign' {
			return Stmt(parse_assign(m))
		}
		'AugAssign' {
			return Stmt(parse_aug_assign(m))
		}
		'AnnAssign' {
			return Stmt(parse_ann_assign(m))
		}
		'For' {
			return Stmt(parse_for(m))
		}
		'AsyncFor' {
			return Stmt(parse_async_for(m))
		}
		'While' {
			return Stmt(parse_while(m))
		}
		'If' {
			return Stmt(parse_if(m))
		}
		'With' {
			return Stmt(parse_with(m))
		}
		'AsyncWith' {
			return Stmt(parse_async_with(m))
		}
		'Raise' {
			return Stmt(parse_raise(m))
		}
		'Try' {
			return Stmt(parse_try(m))
		}
		'TryStar' {
			// Python 3.11 except* (ExceptionGroup) — parse body/handlers like Try;
			// the transpiler emits a warning comment.
			mut t := parse_try(m)
			t.is_exception_group = true
			return Stmt(t)
		}
		'Assert' {
			return Stmt(parse_assert(m))
		}
		'Import' {
			return Stmt(parse_import(m))
		}
		'ImportFrom' {
			return Stmt(parse_import_from(m))
		}
		'Global' {
			return Stmt(parse_global(m))
		}
		'Nonlocal' {
			return Stmt(parse_nonlocal(m))
		}
		'Expr' {
			return Stmt(parse_expr_stmt(m))
		}
		'Pass' {
			return Stmt(Pass{
				loc:                 parse_location(m)
				list_identity_error: (m['list_identity_error'] or { json2.Any('') }).str()
			})
		}
		'Break' {
			return Stmt(Break{
				loc: parse_location(m)
			})
		}
		'Continue' {
			return Stmt(Continue{
				loc: parse_location(m)
			})
		}
		'TypeAlias' {
			name_raw := m['name'] or { return none }
			value_raw := m['value'] or { return none }
			name_expr := parse_expr(name_raw.as_map()) or { return none }
			value_expr := parse_expr(value_raw.as_map()) or { return none }
			return Stmt(TypeAlias{
				name:  name_expr
				value: value_expr
				loc:   parse_location(m)
			})
		}
		'Match' {
			return Stmt(parse_match(m))
		}
		else {
			return none
		}
	}
}

// Parse an expression node
fn parse_expr(m map[string]json2.Any) ?&Expr {
	node_type := m['node_type'] or { return none }.str()
	match node_type {
		'Constant' { return &Expr(parse_constant(m)) }
		'Name' { return &Expr(parse_name(m)) }
		'BinOp' { return &Expr(parse_binop(m)) }
		'UnaryOp' { return &Expr(parse_unaryop(m)) }
		'BoolOp' { return &Expr(parse_boolop(m)) }
		'Compare' { return &Expr(parse_compare(m)) }
		'Call' { return &Expr(parse_call(m)) }
		'Attribute' { return &Expr(parse_attribute(m)) }
		'Subscript' { return &Expr(parse_subscript(m)) }
		'Slice' { return &Expr(parse_slice(m)) }
		'List' { return &Expr(parse_list(m)) }
		'Tuple' { return &Expr(parse_tuple(m)) }
		'Dict' { return &Expr(parse_dict(m)) }
		'Set' { return &Expr(parse_set(m)) }
		'IfExp' { return &Expr(parse_ifexp(m)) }
		'Lambda' { return &Expr(parse_lambda(m)) }
		'ListComp' { return &Expr(parse_list_comp(m)) }
		'SetComp' { return &Expr(parse_set_comp(m)) }
		'DictComp' { return &Expr(parse_dict_comp(m)) }
		'GeneratorExp' { return &Expr(parse_generator_exp(m)) }
		'Await' { return &Expr(parse_await(m)) }
		'Yield' { return &Expr(parse_yield(m)) }
		'YieldFrom' { return &Expr(parse_yield_from(m)) }
		'FormattedValue' { return &Expr(parse_formatted_value(m)) }
		'JoinedStr' { return &Expr(parse_joined_str(m)) }
		'NamedExpr' { return &Expr(parse_named_expr(m)) }
		'Starred' { return &Expr(parse_starred(m)) }
		else { return none }
	}
}

// capture_types_field reads binding names as values, never json2 discriminator keys.
fn capture_types_field(m map[string]json2.Any) map[string]string {
	mut result := map[string]string{}
	for entry in (m['capture_types'] or { json2.Any([]json2.Any{}) }).as_array() {
		record := entry.as_map()
		name := (record['name'] or { json2.Any('') }).str()
		result[name] = (record['annotation'] or { json2.Any('') }).str()
	}
	return result
}

fn parse_function_def(m map[string]json2.Any) FunctionDef {
	mut body := []Stmt{}
	if raw_body := m['body'] {
		for item in raw_body.as_array() {
			if stmt := parse_stmt(item.as_map()) {
				body << stmt
			}
		}
	}
	mut decorators := []Expr{}
	if raw_decs := m['decorator_list'] {
		for item in raw_decs.as_array() {
			if expr := parse_expr(item.as_map()) {
				decorators << expr
			}
		}
	}
	mut mutable_vars := []string{}
	if raw_vars := m['mutable_vars'] {
		for item in raw_vars.as_array() {
			mutable_vars << item.str()
		}
	}
	return FunctionDef{
		is_nested:              (m['is_nested'] or { json2.Any(false) }).bool()
		is_recursive:           (m['is_recursive'] or { json2.Any(false) }).bool()
		capture_names:          (m['capture_names'] or { json2.Any([]json2.Any{}) }).as_array().map(it.str())
		capture_mutable:        (m['capture_mutable'] or { json2.Any([]json2.Any{}) }).as_array().map(it.str())
		capture_refusal:        (m['capture_refusal'] or { json2.Any('') }).str()
		capture_types:          capture_types_field(m)
		raises:                 (m['raises'] or { json2.Any(false) }).bool()
		name:                   m['name'] or { json2.Any('') }.str()
		args:                   parse_arguments(m['args'] or { json2.Any(map[string]json2.Any{}) })
		body:                   body
		decorator_list:         decorators
		returns:                parse_optional_expr(m['returns'] or { json2.Any(json2.Null{}) })
		type_comment:           parse_optional_string(m['type_comment'] or { json2.Any(json2.Null{}) })
		loc:                    parse_location(m)
		is_generator:           m['is_generator'] or { json2.Any(false) }.bool()
		is_void:                m['is_void'] or { json2.Any(false) }.bool()
		mutable_vars:           mutable_vars
		is_class_method:        m['is_class_method'] or { json2.Any(false) }.bool()
		class_name:             m['class_name'] or { json2.Any('') }.str()
		decorator_kind:         m['decorator_kind'] or { json2.Any('') }.str()
		dunder_op:              m['dunder_op'] or { json2.Any('') }.str()
		v_annotation:           m['v_annotation'] or { json2.Any('') }.str()
		condition_walrus_names: (m['condition_walrus_names'] or { json2.Any([]json2.Any{}) }).as_array().map(it.str())
	}
}

// Parse AsyncFunctionDef
fn parse_async_function_def(m map[string]json2.Any) AsyncFunctionDef {
	fd := parse_function_def(m)
	return AsyncFunctionDef{
		is_nested:              fd.is_nested
		is_recursive:           fd.is_recursive
		capture_names:          fd.capture_names
		capture_mutable:        fd.capture_mutable
		capture_refusal:        fd.capture_refusal
		capture_types:          fd.capture_types
		name:                   fd.name
		args:                   fd.args
		body:                   fd.body
		decorator_list:         fd.decorator_list
		returns:                fd.returns
		type_comment:           fd.type_comment
		loc:                    fd.loc
		is_generator:           fd.is_generator
		is_void:                fd.is_void
		mutable_vars:           fd.mutable_vars
		is_class_method:        fd.is_class_method
		class_name:             fd.class_name
		decorator_kind:         fd.decorator_kind
		dunder_op:              fd.dunder_op
		v_annotation:           fd.v_annotation
		condition_walrus_names: fd.condition_walrus_names
	}
}

// Parse ClassDef
fn parse_class_def(m map[string]json2.Any) ClassDef {
	mut body := []Stmt{}
	if raw_body := m['body'] {
		for item in raw_body.as_array() {
			if stmt := parse_stmt(item.as_map()) {
				body << stmt
			}
		}
	}
	mut bases := []Expr{}
	if raw_bases := m['bases'] {
		for item in raw_bases.as_array() {
			if expr := parse_expr(item.as_map()) {
				bases << expr
			}
		}
	}
	mut keywords := []Keyword{}
	if raw_kws := m['keywords'] {
		for item in raw_kws.as_array() {
			keywords << parse_keyword(item.as_map())
		}
	}
	mut decorators := []Expr{}
	if raw_decs := m['decorator_list'] {
		for item in raw_decs.as_array() {
			if expr := parse_expr(item.as_map()) {
				decorators << expr
			}
		}
	}
	mut declarations := map[string]string{}
	if raw_decls := m['declarations'] {
		for pair in raw_decls.as_array() {
			decl := pair.as_array()
			declarations[decl[0].str()] = decl[1].str()
		}
	}
	mut field_bool_text := map[string]string{}
	for pair in (m['field_bool_text'] or { json2.Any([]json2.Any{}) }).as_array() {
		field_bool_text[pair.as_array()[0].str()] = pair.as_array()[1].str()
	}
	mut class_defaults := map[string]Expr{}
	mut unresolved_init_fields := []string{}
	if raw_fields := m['unresolved_init_fields'] {
		for item in raw_fields.as_array() {
			unresolved_init_fields << item.str()
		}
	}
	if raw_defaults := m['class_defaults'] {
		for pair in raw_defaults.as_array() {
			default := pair.as_array()
			if expr := parse_expr(default[1].as_map()) {
				class_defaults[default[0].str()] = expr
			}
		}
	}
	mut docstring := ?string(none)
	if raw_doc := m['docstring_comment'] {
		s := raw_doc.str()
		if s.len > 0 {
			docstring = s
		}
	}
	mut type_params := []string{}
	if raw_tp := m['type_params'] {
		for item in raw_tp.as_array() {
			type_params << item.str()
		}
	}
	return ClassDef{
		name:                   m['name'] or { json2.Any('') }.str()
		bases:                  bases
		keywords:               keywords
		body:                   body
		decorator_list:         decorators
		loc:                    parse_location(m)
		declarations:           declarations
		field_bool_text:        field_bool_text
		unresolved_init_fields: unresolved_init_fields
		class_defaults:         class_defaults
		docstring_comment:      docstring
		is_protocol:            m['is_protocol'] or { json2.Any(false) }.bool()
		type_params:            type_params
		repr_text:              m['repr_text'] or { json2.Any(false) }.bool()
		text_fields:            (m['text_fields'] or { json2.Any([]json2.Any{}) }).as_array().map(it.str())
		text_open_floats:       (m['text_open_floats'] or { json2.Any([]json2.Any{}) }).as_array().map(it.str())
	}
}

// Parse Arguments
fn parse_arguments(raw json2.Any) Arguments {
	m := raw.as_map()
	mut args := []Arg{}
	if raw_args := m['args'] {
		for item in raw_args.as_array() {
			args << parse_arg(item.as_map())
		}
	}
	mut posonlyargs := []Arg{}
	if raw_pos := m['posonlyargs'] {
		for item in raw_pos.as_array() {
			posonlyargs << parse_arg(item.as_map())
		}
	}
	mut kwonlyargs := []Arg{}
	if raw_kw := m['kwonlyargs'] {
		for item in raw_kw.as_array() {
			kwonlyargs << parse_arg(item.as_map())
		}
	}
	mut defaults := []Expr{}
	if raw_defs := m['defaults'] {
		for item in raw_defs.as_array() {
			if expr := parse_expr(item.as_map()) {
				defaults << expr
			}
		}
	}
	mut kw_defaults := []?Expr{}
	if raw_kw_defs := m['kw_defaults'] {
		for item in raw_kw_defs.as_array() {
			kw_defaults << parse_optional_expr(item)
		}
	}
	return Arguments{
		posonlyargs: posonlyargs
		args:        args
		vararg:      parse_optional_arg(m['vararg'] or { json2.Any(json2.Null{}) })
		kwonlyargs:  kwonlyargs
		kw_defaults: kw_defaults
		kwarg:       parse_optional_arg(m['kwarg'] or { json2.Any(json2.Null{}) })
		defaults:    defaults
	}
}

// Parse Arg
fn parse_arg(m map[string]json2.Any) Arg {
	return Arg{
		arg:          m['arg'] or { json2.Any('') }.str()
		annotation:   parse_optional_expr(m['annotation'] or { json2.Any(json2.Null{}) })
		type_comment: parse_optional_string(m['type_comment'] or { json2.Any(json2.Null{}) })
		is_mutable:   (m['is_mutable'] or { json2.Any(true) }).bool()
		v_annotation: parse_type_annotation(m) or { '' }
		loc:          parse_location(m)
	}
}

fn parse_optional_arg(raw json2.Any) ?Arg {
	if raw is json2.Null {
		return none
	}
	m := raw.as_map()
	if m.len == 0 {
		return none
	}
	return parse_arg(m)
}

// Parse Keyword
fn parse_keyword(m map[string]json2.Any) Keyword {
	return Keyword{
		arg:   parse_optional_string(m['arg'] or { json2.Any(json2.Null{}) })
		value: parse_expr(map_field(m, 'value')) or {
			&Expr(Constant{
				value: NoneValue{}
			})
		}
		loc:   parse_location(m)
	}
}

// Parse Return
fn parse_return(m map[string]json2.Any) Return {
	return Return{
		value: parse_optional_expr(m['value'] or { json2.Any(json2.Null{}) })
		loc:   parse_location(m)
	}
}

// Parse Delete
fn parse_delete(m map[string]json2.Any) Delete {
	mut targets := []Expr{}
	if raw_targets := m['targets'] {
		for item in raw_targets.as_array() {
			if expr := parse_expr(item.as_map()) {
				targets << expr
			}
		}
	}
	return Delete{
		targets: targets
		loc:     parse_location(m)
	}
}

// Parse Assign
fn parse_assign(m map[string]json2.Any) Assign {
	mut targets := []Expr{}
	if raw_targets := m['targets'] {
		for item in raw_targets.as_array() {
			if expr := parse_expr(item.as_map()) {
				targets << expr
			}
		}
	}
	mut redefined := []string{}
	if raw_redef := m['redefined_targets'] {
		for item in raw_redef.as_array() {
			redefined << item.str()
		}
	}
	return Assign{
		targets:           targets
		value:             parse_expr(map_field(m, 'value')) or {
			&Expr(Constant{
				value: NoneValue{}
			})
		}
		type_comment:      parse_optional_string(m['type_comment'] or { json2.Any(json2.Null{}) })
		loc:               parse_location(m)
		redefined_targets: redefined
		is_typevar_assign: m['is_typevar_assign'] or { json2.Any(false) }.bool()
		literal_values:    (m['literal_values'] or { json2.Any([]json2.Any{}) }).as_array().map(it.str())
		literal_name:      m['literal_name'] or { json2.Any('') }.str()
	}
}

// Parse AugAssign
fn parse_aug_assign(m map[string]json2.Any) AugAssign {
	return AugAssign{
		target: parse_expr(map_field(m, 'target')) or {
			&Expr(Constant{
				value: NoneValue{}
			})
		}
		op:     parse_operator(map_field(m, 'op'))
		value:  parse_expr(map_field(m, 'value')) or {
			&Expr(Constant{
				value: NoneValue{}
			})
		}
		loc:    parse_location(m)
	}
}

// Parse AnnAssign
fn parse_ann_assign(m map[string]json2.Any) AnnAssign {
	return AnnAssign{
		target:     parse_expr(map_field(m, 'target')) or {
			&Expr(Constant{
				value: NoneValue{}
			})
		}
		annotation: parse_expr(map_field(m, 'annotation')) or {
			&Expr(Constant{
				value: NoneValue{}
			})
		}
		value:      parse_optional_expr(m['value'] or { json2.Any(json2.Null{}) })
		simple:     m['simple'] or { json2.Any(0) }.int()
		loc:        parse_location(m)
	}
}

// Parse For
fn parse_for(m map[string]json2.Any) For {
	mut body := []Stmt{}
	if raw_body := m['body'] {
		for item in raw_body.as_array() {
			if stmt := parse_stmt(item.as_map()) {
				body << stmt
			}
		}
	}
	mut orelse := []Stmt{}
	if raw_else := m['orelse'] {
		for item in raw_else.as_array() {
			if stmt := parse_stmt(item.as_map()) {
				orelse << stmt
			}
		}
	}
	return For{
		target:       parse_expr(map_field(m, 'target')) or {
			&Expr(Constant{
				value: NoneValue{}
			})
		}
		iter:         parse_expr(map_field(m, 'iter')) or {
			&Expr(Constant{
				value: NoneValue{}
			})
		}
		body:         body
		orelse:       orelse
		type_comment: parse_optional_string(m['type_comment'] or { json2.Any(json2.Null{}) })
		loc:          parse_location(m)
		level:        m['level'] or { json2.Any(0) }.int()
	}
}

// Parse AsyncFor
fn parse_async_for(m map[string]json2.Any) AsyncFor {
	f := parse_for(m)
	return AsyncFor{
		target:       f.target
		iter:         f.iter
		body:         f.body
		orelse:       f.orelse
		type_comment: f.type_comment
		loc:          f.loc
		level:        f.level
	}
}

// Parse While
fn parse_while(m map[string]json2.Any) While {
	mut body := []Stmt{}
	if raw_body := m['body'] {
		for item in raw_body.as_array() {
			if stmt := parse_stmt(item.as_map()) {
				body << stmt
			}
		}
	}
	mut orelse := []Stmt{}
	if raw_else := m['orelse'] {
		for item in raw_else.as_array() {
			if stmt := parse_stmt(item.as_map()) {
				orelse << stmt
			}
		}
	}
	return While{
		test:   parse_expr(map_field(m, 'test')) or {
			&Expr(Constant{
				value: NoneValue{}
			})
		}
		body:   body
		orelse: orelse
		loc:    parse_location(m)
		level:  m['level'] or { json2.Any(0) }.int()
	}
}

// Parse If
fn parse_if(m map[string]json2.Any) If {
	mut body := []Stmt{}
	if raw_body := m['body'] {
		for item in raw_body.as_array() {
			if stmt := parse_stmt(item.as_map()) {
				body << stmt
			}
		}
	}
	mut orelse := []Stmt{}
	if raw_else := m['orelse'] {
		for item in raw_else.as_array() {
			if stmt := parse_stmt(item.as_map()) {
				orelse << stmt
			}
		}
	}
	return If{
		int_default:            (m['int_default'] or { json2.Any('') }).str()
		lower_condition_walrus: m['lower_condition_walrus'] or { json2.Any(false) }.bool()
		test:                   parse_expr(map_field(m, 'test')) or {
			&Expr(Constant{
				value: NoneValue{}
			})
		}
		body:                   body
		orelse:                 orelse
		loc:                    parse_location(m)
		level:                  m['level'] or { json2.Any(0) }.int()
	}
}

// Parse With
fn parse_with(m map[string]json2.Any) With {
	mut items := []WithItem{}
	if raw_items := m['items'] {
		for item in raw_items.as_array() {
			items << parse_with_item(item.as_map())
		}
	}
	mut body := []Stmt{}
	if raw_body := m['body'] {
		for item in raw_body.as_array() {
			if stmt := parse_stmt(item.as_map()) {
				body << stmt
			}
		}
	}
	return With{
		items:        items
		body:         body
		type_comment: parse_optional_string(m['type_comment'] or { json2.Any(json2.Null{}) })
		loc:          parse_location(m)
	}
}

fn parse_with_item(m map[string]json2.Any) WithItem {
	return WithItem{
		context_expr:  parse_expr(map_field(m, 'context_expr')) or {
			&Expr(Constant{
				value: NoneValue{}
			})
		}
		optional_vars: parse_optional_expr(m['optional_vars'] or { json2.Any(json2.Null{}) })
	}
}

// Parse AsyncWith
fn parse_async_with(m map[string]json2.Any) AsyncWith {
	w := parse_with(m)
	return AsyncWith{
		items:        w.items
		body:         w.body
		type_comment: w.type_comment
		loc:          w.loc
	}
}

// Parse Raise
fn parse_raise(m map[string]json2.Any) Raise {
	return Raise{
		mode:  (m['mode'] or { json2.Any('') }).str()
		guard: (m['guard'] or { json2.Any(0) }).int()
		bases: (m['bases'] or { json2.Any([]json2.Any{}) }).as_array().map(it.str())
		exc:   parse_optional_expr(m['exc'] or { json2.Any(json2.Null{}) })
		cause: parse_optional_expr(m['cause'] or { json2.Any(json2.Null{}) })
		loc:   parse_location(m)
	}
}

// Parse Try
fn parse_try(m map[string]json2.Any) Try {
	mut body := []Stmt{}
	if raw_body := m['body'] {
		for item in raw_body.as_array() {
			if stmt := parse_stmt(item.as_map()) {
				body << stmt
			}
		}
	}
	mut handlers := []ExceptHandler{}
	if raw_handlers := m['handlers'] {
		for item in raw_handlers.as_array() {
			handlers << parse_except_handler(item.as_map())
		}
	}
	mut orelse := []Stmt{}
	if raw_else := m['orelse'] {
		for item in raw_else.as_array() {
			if stmt := parse_stmt(item.as_map()) {
				orelse << stmt
			}
		}
	}
	mut finalbody := []Stmt{}
	if raw_final := m['finalbody'] {
		for item in raw_final.as_array() {
			if stmt := parse_stmt(item.as_map()) {
				finalbody << stmt
			}
		}
	}
	return Try{
		guard:     (m['guard'] or { json2.Any(0) }).int()
		body:      body
		handlers:  handlers
		orelse:    orelse
		finalbody: finalbody
		loc:       parse_location(m)
	}
}

fn parse_except_handler(m map[string]json2.Any) ExceptHandler {
	mut body := []Stmt{}
	if raw_body := m['body'] {
		for item in raw_body.as_array() {
			if stmt := parse_stmt(item.as_map()) {
				body << stmt
			}
		}
	}
	return ExceptHandler{
		classes: (m['classes'] or { json2.Any([]json2.Any{}) }).as_array().map(it.str())
		typ:     parse_optional_expr(m['type'] or { json2.Any(json2.Null{}) })
		name:    parse_optional_string(m['name'] or { json2.Any(json2.Null{}) })
		body:    body
		loc:     parse_location(m)
	}
}

// Parse Assert
fn parse_assert(m map[string]json2.Any) Assert {
	return Assert{
		test: parse_expr(map_field(m, 'test')) or {
			&Expr(Constant{
				value: NoneValue{}
			})
		}
		msg:  parse_optional_expr(m['msg'] or { json2.Any(json2.Null{}) })
		loc:  parse_location(m)
	}
}

// Parse Import
fn parse_import(m map[string]json2.Any) Import {
	mut names := []Alias{}
	if raw_names := m['names'] {
		for item in raw_names.as_array() {
			names << parse_alias(item.as_map())
		}
	}
	return Import{
		names: names
		loc:   parse_location(m)
	}
}

// Parse ImportFrom
fn parse_import_from(m map[string]json2.Any) ImportFrom {
	mut names := []Alias{}
	if raw_names := m['names'] {
		for item in raw_names.as_array() {
			names << parse_alias(item.as_map())
		}
	}
	return ImportFrom{
		mod:   parse_optional_string(m['module'] or { json2.Any(json2.Null{}) })
		names: names
		level: m['level'] or { json2.Any(0) }.int()
		loc:   parse_location(m)
	}
}

fn parse_alias(m map[string]json2.Any) Alias {
	return Alias{
		name:   m['name'] or { json2.Any('') }.str()
		asname: parse_optional_string(m['asname'] or { json2.Any(json2.Null{}) })
		loc:    parse_location(m)
	}
}

// Parse Global
fn parse_global(m map[string]json2.Any) Global {
	mut names := []string{}
	if raw_names := m['names'] {
		for item in raw_names.as_array() {
			names << item.str()
		}
	}
	return Global{
		names: names
		loc:   parse_location(m)
	}
}

// Parse Nonlocal
fn parse_nonlocal(m map[string]json2.Any) Nonlocal {
	mut names := []string{}
	if raw_names := m['names'] {
		for item in raw_names.as_array() {
			names << item.str()
		}
	}
	return Nonlocal{
		names: names
		loc:   parse_location(m)
	}
}

// Parse ExprStmt
fn parse_expr_stmt(m map[string]json2.Any) ExprStmt {
	return ExprStmt{
		value: parse_expr(map_field(m, 'value')) or {
			&Expr(Constant{
				value: NoneValue{}
			})
		}
		loc:   parse_location(m)
	}
}

// Parse Constant
fn parse_constant(m map[string]json2.Any) Constant {
	raw_val := m['value'] or { json2.Any(json2.Null{}) }
	annotation := parse_type_annotation(m) or { '' }
	value := if annotation == 'float' && raw_val !is json2.Null {
		ConstantValue(raw_val.f64())
	} else {
		parse_constant_value(raw_val)
	}
	return Constant{
		value:        value
		kind:         parse_optional_string(m['kind'] or { json2.Any(json2.Null{}) })
		loc:          parse_location(m)
		v_annotation: annotation
	}
}

fn parse_constant_value(raw json2.Any) ConstantValue {
	if raw is json2.Null {
		return NoneValue{}
	}
	if raw is map[string]json2.Any {
		m := raw as map[string]json2.Any
		if typ := m['node_type'] {
			typ_str := typ.str()
			if typ_str == 'Ellipsis' {
				return EllipsisValue{}
			}
			if typ_str == 'int' {
				digits := (m['decimal'] or { json2.Any('') }).str()
				if signed := strconv.common_parse_int(digits, 10, 64, true, true) {
					return signed
				}
				return strconv.parse_uint(digits, 10, 64) or { return NoneValue{} }
			}
			if typ_str == 'bytes' {
				mut data := []u8{}
				if val := m['value'] {
					for b in val.as_array() {
						data << u8(b.int())
					}
				}
				return BytesValue{
					data: data
				}
			}
			if typ_str == 'complex' {
				// Frontend emits complex literal as {"node_type":"complex","real":...,"imag":...}
				real := (m['real'] or { json2.Any(0.0) }).f64()
				imag := (m['imag'] or { json2.Any(0.0) }).f64()
				return ComplexValue{
					real: real
					imag: imag
				}
			}
		}
	}
	match raw {
		bool {
			return ConstantValue(raw as bool)
		}
		i64 {
			val := raw as i64
			if val >= i64(-2147483647) - 1 && val <= i64(2147483647) {
				return ConstantValue(int(val))
			}
			return ConstantValue(val)
		}
		f64 {
			val := raw as f64
			int_val := i64(val)
			if f64(int_val) == val && int_val >= i64(-2147483647) - 1 && int_val <= i64(2147483647) {
				return ConstantValue(int(int_val))
			}
			return ConstantValue(val)
		}
		string {
			return ConstantValue(raw as string)
		}
		else {
			return NoneValue{}
		}
	}
}

// Parse Name
fn parse_name(m map[string]json2.Any) Name {
	return Name{
		id:           m['id'] or { json2.Any('') }.str()
		ctx:          parse_context(map_field(m, 'ctx'))
		loc:          parse_location(m)
		is_mutable:   m['is_mutable'] or { json2.Any(false) }.bool()
		v_annotation: parse_type_annotation(m) or { '' }
		math_member:  (m['math_member'] or { json2.Any('') }).str()
		api:          (m['api'] or { json2.Any('') }).str()
		class_path:   (m['class_path'] or { json2.Any('') }).str()
	}
}

// Parse context
fn parse_context(m map[string]json2.Any) ExprContext {
	ctx_type := m['node_type'] or { json2.Any('Load') }.str()
	return match ctx_type {
		'Store' { ExprContext(Store{}) }
		'Del' { ExprContext(Del{}) }
		else { ExprContext(Load{}) }
	}
}

// Parse BinOp
fn parse_binop(m map[string]json2.Any) BinOp {
	return BinOp{
		left:         parse_expr(map_field(m, 'left')) or {
			&Expr(Constant{
				value: NoneValue{}
			})
		}
		op:           parse_operator(map_field(m, 'op'))
		right:        parse_expr(map_field(m, 'right')) or {
			&Expr(Constant{
				value: NoneValue{}
			})
		}
		loc:          parse_location(m)
		v_annotation: parse_type_annotation(m) or { '' }
		list_items:   (m['list_items'] or { json2.Any('') }).str()
	}
}

// Parse Operator
fn parse_operator(m map[string]json2.Any) Operator {
	op_type := m['node_type'] or { json2.Any('Add') }.str()
	return match op_type {
		'Sub' { Operator(Sub{}) }
		'Mult' { Operator(Mult{}) }
		'MatMult' { Operator(MatMult{}) }
		'Div' { Operator(Div{}) }
		'Mod' { Operator(Mod{}) }
		'Pow' { Operator(Pow{}) }
		'LShift' { Operator(LShift{}) }
		'RShift' { Operator(RShift{}) }
		'BitOr' { Operator(BitOr{}) }
		'BitXor' { Operator(BitXor{}) }
		'BitAnd' { Operator(BitAnd{}) }
		'FloorDiv' { Operator(FloorDiv{}) }
		else { Operator(Add{}) }
	}
}

// Parse UnaryOp
fn parse_unaryop(m map[string]json2.Any) UnaryOp {
	return UnaryOp{
		op:           parse_unary_operator(map_field(m, 'op'))
		operand:      parse_expr(map_field(m, 'operand')) or {
			&Expr(Constant{
				value: NoneValue{}
			})
		}
		loc:          parse_location(m)
		v_annotation: parse_type_annotation(m) or { '' }
	}
}

fn parse_unary_operator(m map[string]json2.Any) UnaryOperator {
	op_type := m['node_type'] or { json2.Any('Not') }.str()
	return match op_type {
		'Invert' { UnaryOperator(Invert{}) }
		'UAdd' { UnaryOperator(UAdd{}) }
		'USub' { UnaryOperator(USub{}) }
		else { UnaryOperator(Not{}) }
	}
}

// Parse BoolOp
fn parse_boolop(m map[string]json2.Any) BoolOp {
	mut values := []Expr{}
	if raw_values := m['values'] {
		for item in raw_values.as_array() {
			if expr := parse_expr(item.as_map()) {
				values << expr
			}
		}
	}
	return BoolOp{
		op:           parse_bool_operator(map_field(m, 'op'))
		values:       values
		loc:          parse_location(m)
		v_annotation: parse_type_annotation(m) or { '' }
	}
}

fn parse_bool_operator(m map[string]json2.Any) BoolOperator {
	op_type := m['node_type'] or { json2.Any('And') }.str()
	return match op_type {
		'Or' { BoolOperator(Or{}) }
		else { BoolOperator(And{}) }
	}
}

// Parse Compare
fn parse_compare(m map[string]json2.Any) Compare {
	mut ops := []CmpOp{}
	if raw_ops := m['ops'] {
		for item in raw_ops.as_array() {
			ops << parse_cmp_op(item.as_map())
		}
	}
	mut comparators := []Expr{}
	if raw_comps := m['comparators'] {
		for item in raw_comps.as_array() {
			if expr := parse_expr(item.as_map()) {
				comparators << expr
			}
		}
	}
	return Compare{
		truth_test:   (m['truth_test'] or { json2.Any(false) }).bool()
		same_object:  (m['same_object'] or { json2.Any(false) }).bool()
		left:         parse_expr(map_field(m, 'left')) or {
			&Expr(Constant{
				value: NoneValue{}
			})
		}
		ops:          ops
		comparators:  comparators
		loc:          parse_location(m)
		v_annotation: parse_type_annotation(m) or { '' }
	}
}

fn parse_cmp_op(m map[string]json2.Any) CmpOp {
	op_type := m['node_type'] or { json2.Any('Eq') }.str()
	return match op_type {
		'NotEq' { CmpOp(NotEq{}) }
		'Lt' { CmpOp(Lt{}) }
		'LtE' { CmpOp(LtE{}) }
		'Gt' { CmpOp(Gt{}) }
		'GtE' { CmpOp(GtE{}) }
		'Is' { CmpOp(Is{}) }
		'IsNot' { CmpOp(IsNot{}) }
		'In' { CmpOp(In{}) }
		'NotIn' { CmpOp(NotIn{}) }
		else { CmpOp(Eq{}) }
	}
}

// Parse Call
fn parse_call(m map[string]json2.Any) Call {
	mut args := []Expr{}
	if raw_args := m['args'] {
		for item in raw_args.as_array() {
			if expr := parse_expr(item.as_map()) {
				args << expr
			}
		}
	}
	mut keywords := []Keyword{}
	if raw_kws := m['keywords'] {
		for item in raw_kws.as_array() {
			keywords << parse_keyword(item.as_map())
		}
	}
	return Call{
		isinstance_dynamic_types: (m['isinstance_dynamic_types'] or { json2.Any(false) }).bool()
		isinstance_nominal:       (m['isinstance_nominal'] or { json2.Any('') }).str()
		subject_class:            (m['subject_class'] or { json2.Any('') }).str()
		api:                      (m['api'] or { json2.Any('') }).str()
		callee_returns:           parse_optional_expr(m['callee_returns'] or { json2.Any(json2.Null{}) })
		propagate:                (m['propagate'] or { json2.Any(false) }).bool()
		guard:                    (m['guard'] or { json2.Any(0) }).int()
		func:                     parse_expr(map_field(m, 'func')) or {
			&Expr(Constant{
				value: NoneValue{}
			})
		}
		args:                     args
		keywords:                 keywords
		loc:                      parse_location(m)
		v_annotation:             parse_type_annotation(m) or { '' }
	}
}

// Parse Attribute
fn parse_attribute(m map[string]json2.Any) Attribute {
	return Attribute{
		bound_append: (m['bound_append'] or { json2.Any('') }).str()
		value:        parse_expr(map_field(m, 'value')) or {
			&Expr(Constant{
				value: NoneValue{}
			})
		}
		attr:         m['attr'] or { json2.Any('') }.str()
		ctx:          parse_context(map_field(m, 'ctx'))
		loc:          parse_location(m)
		v_annotation: parse_type_annotation(m) or { '' }
		api:          (m['api'] or { json2.Any('') }).str()
		class_path:   (m['class_path'] or { json2.Any('') }).str()
	}
}

// Parse Subscript
fn parse_subscript(m map[string]json2.Any) Subscript {
	return Subscript{
		value:         parse_expr(map_field(m, 'value')) or {
			&Expr(Constant{
				value: NoneValue{}
			})
		}
		slice:         parse_expr(map_field(m, 'slice')) or {
			&Expr(Constant{
				value: NoneValue{}
			})
		}
		ctx:           parse_context(map_field(m, 'ctx'))
		loc:           parse_location(m)
		v_annotation:  parse_type_annotation(m)
		is_annotation: m['is_annotation'] or { json2.Any(false) }.bool()
		key_read:      (m['key_read'] or { json2.Any('') }).str()
		route:         (m['route'] or { json2.Any(0) }).int()
	}
}

// Parse Slice
fn parse_slice(m map[string]json2.Any) Slice {
	return Slice{
		lower: parse_optional_expr(m['lower'] or { json2.Any(json2.Null{}) })
		upper: parse_optional_expr(m['upper'] or { json2.Any(json2.Null{}) })
		step:  parse_optional_expr(m['step'] or { json2.Any(json2.Null{}) })
		loc:   parse_location(m)
	}
}

// Parse List
fn parse_list(m map[string]json2.Any) List {
	mut elts := []Expr{}
	if raw_elts := m['elts'] {
		for item in raw_elts.as_array() {
			if expr := parse_expr(item.as_map()) {
				elts << expr
			}
		}
	}
	return List{
		elts:         elts
		ctx:          parse_context(map_field(m, 'ctx'))
		loc:          parse_location(m)
		v_annotation: parse_type_annotation(m) or { '' }
		list_items:   (m['list_items'] or { json2.Any('') }).str()
	}
}

// Parse Tuple
fn parse_tuple(m map[string]json2.Any) Tuple {
	mut elts := []Expr{}
	if raw_elts := m['elts'] {
		for item in raw_elts.as_array() {
			if expr := parse_expr(item.as_map()) {
				elts << expr
			}
		}
	}
	return Tuple{
		elts:         elts
		ctx:          parse_context(map_field(m, 'ctx'))
		loc:          parse_location(m)
		v_annotation: parse_type_annotation(m) or { '' }
	}
}

// Parse Dict
fn parse_dict(m map[string]json2.Any) Dict {
	mut keys := []?Expr{}
	if raw_keys := m['keys'] {
		for item in raw_keys.as_array() {
			keys << parse_optional_expr(item)
		}
	}
	mut values := []Expr{}
	if raw_values := m['values'] {
		for item in raw_values.as_array() {
			if expr := parse_expr(item.as_map()) {
				values << expr
			}
		}
	}
	return Dict{
		keys:         keys
		values:       values
		loc:          parse_location(m)
		v_annotation: parse_type_annotation(m) or { '' }
	}
}

// Parse Set
fn parse_set(m map[string]json2.Any) Set {
	mut elts := []Expr{}
	if raw_elts := m['elts'] {
		for item in raw_elts.as_array() {
			if expr := parse_expr(item.as_map()) {
				elts << expr
			}
		}
	}
	return Set{
		elts:         elts
		loc:          parse_location(m)
		v_annotation: parse_type_annotation(m) or { '' }
	}
}

// Parse IfExp
fn parse_ifexp(m map[string]json2.Any) IfExp {
	return IfExp{
		test:   parse_expr(map_field(m, 'test')) or {
			&Expr(Constant{
				value: NoneValue{}
			})
		}
		body:   parse_expr(map_field(m, 'body')) or {
			&Expr(Constant{
				value: NoneValue{}
			})
		}
		orelse: parse_expr(map_field(m, 'orelse')) or {
			&Expr(Constant{
				value: NoneValue{}
			})
		}
		loc:    parse_location(m)
	}
}

// Parse Lambda
fn parse_lambda(m map[string]json2.Any) Lambda {
	mut lam := Lambda{
		list_identity_error: (m['list_identity_error'] or { json2.Any('') }).str()
		args:                parse_arguments(m['args'] or { json2.Any(map[string]json2.Any{}) })
		body:                parse_expr(map_field(m, 'body')) or {
			&Expr(Constant{
				value: NoneValue{}
			})
		}
		loc:                 parse_location(m)
	}
	if ann := parse_type_annotation(m) {
		lam.v_annotation = ann
	}
	// Optional inlinable/body_src hints
	if raw_inl := m['inlinable'] {
		lam.inlinable = raw_inl.bool()
	}
	if raw_src := m['body_src'] {
		s := raw_src.str()
		if s.len > 0 {
			lam.body_src = s
		}
	}
	return lam
}

// Parse ListComp
fn parse_list_comp(m map[string]json2.Any) ListComp {
	mut generators := []Comprehension{}
	if raw_gens := m['generators'] {
		for item in raw_gens.as_array() {
			generators << parse_comprehension(item.as_map())
		}
	}
	return ListComp{
		elt:        parse_expr(map_field(m, 'elt')) or {
			&Expr(Constant{
				value: NoneValue{}
			})
		}
		generators: generators
		loc:        parse_location(m)
	}
}

// Parse SetComp
fn parse_set_comp(m map[string]json2.Any) SetComp {
	mut generators := []Comprehension{}
	if raw_gens := m['generators'] {
		for item in raw_gens.as_array() {
			generators << parse_comprehension(item.as_map())
		}
	}
	return SetComp{
		elt:        parse_expr(map_field(m, 'elt')) or {
			&Expr(Constant{
				value: NoneValue{}
			})
		}
		generators: generators
		loc:        parse_location(m)
	}
}

// Parse DictComp
fn parse_dict_comp(m map[string]json2.Any) DictComp {
	mut generators := []Comprehension{}
	if raw_gens := m['generators'] {
		for item in raw_gens.as_array() {
			generators << parse_comprehension(item.as_map())
		}
	}
	return DictComp{
		key:        parse_expr(map_field(m, 'key')) or {
			&Expr(Constant{
				value: NoneValue{}
			})
		}
		value:      parse_expr(map_field(m, 'value')) or {
			&Expr(Constant{
				value: NoneValue{}
			})
		}
		generators: generators
		loc:        parse_location(m)
	}
}

// Parse GeneratorExp
fn parse_generator_exp(m map[string]json2.Any) GeneratorExp {
	mut generators := []Comprehension{}
	if raw_gens := m['generators'] {
		for item in raw_gens.as_array() {
			generators << parse_comprehension(item.as_map())
		}
	}
	return GeneratorExp{
		elt:        parse_expr(map_field(m, 'elt')) or {
			&Expr(Constant{
				value: NoneValue{}
			})
		}
		generators: generators
		loc:        parse_location(m)
	}
}

fn parse_comprehension(m map[string]json2.Any) Comprehension {
	mut ifs := []Expr{}
	if raw_ifs := m['ifs'] {
		for item in raw_ifs.as_array() {
			if expr := parse_expr(item.as_map()) {
				ifs << expr
			}
		}
	}
	return Comprehension{
		target:       parse_expr(map_field(m, 'target')) or {
			&Expr(Constant{
				value: NoneValue{}
			})
		}
		iter:         parse_expr(map_field(m, 'iter')) or {
			&Expr(Constant{
				value: NoneValue{}
			})
		}
		ifs:          ifs
		is_async:     m['is_async'] or { json2.Any(false) }.bool()
		nested_scope: m['nested_scope'] or { json2.Any('') }.str()
	}
}

// Parse Await
fn parse_await(m map[string]json2.Any) Await {
	return Await{
		value: parse_expr(map_field(m, 'value')) or {
			&Expr(Constant{
				value: NoneValue{}
			})
		}
		loc:   parse_location(m)
	}
}

// Parse Yield
fn parse_yield(m map[string]json2.Any) Yield {
	return Yield{
		used_as_value: m['used_as_value'] or { json2.Any(false) }.bool()
		value:         parse_optional_expr(m['value'] or { json2.Any(json2.Null{}) })
		loc:           parse_location(m)
	}
}

// Parse YieldFrom
fn parse_yield_from(m map[string]json2.Any) YieldFrom {
	return YieldFrom{
		used_as_value: m['used_as_value'] or { json2.Any(false) }.bool()
		value:         parse_expr(map_field(m, 'value')) or {
			&Expr(Constant{
				value: NoneValue{}
			})
		}
		loc:           parse_location(m)
	}
}

// Parse FormattedValue
fn parse_formatted_value(m map[string]json2.Any) FormattedValue {
	return FormattedValue{
		value:         parse_expr(map_field(m, 'value')) or {
			&Expr(Constant{
				value: NoneValue{}
			})
		}
		conversion:    m['conversion'] or { json2.Any(-1) }.int()
		format_spec:   parse_optional_expr(m['format_spec'] or { json2.Any(json2.Null{}) })
		nested_format: m['nested_format'] or { json2.Any('') }.str()
		loc:           parse_location(m)
	}
}

// Parse JoinedStr
fn parse_joined_str(m map[string]json2.Any) JoinedStr {
	mut values := []Expr{}
	if raw_values := m['values'] {
		for item in raw_values.as_array() {
			if expr := parse_expr(item.as_map()) {
				values << expr
			}
		}
	}
	return JoinedStr{
		values: values
		loc:    parse_location(m)
	}
}

// Parse NamedExpr
fn parse_named_expr(m map[string]json2.Any) NamedExpr {
	mut ne := NamedExpr{
		target: parse_expr(map_field(m, 'target')) or {
			&Expr(Constant{
				value: NoneValue{}
			})
		}
		value:  parse_expr(map_field(m, 'value')) or {
			&Expr(Constant{
				value: NoneValue{}
			})
		}
		loc:    parse_location(m)
	}
	ne.hoist = (m['hoist'] or { json2.Any(false) }).bool()
	return ne
}

// Parse Starred
fn parse_starred(m map[string]json2.Any) Starred {
	return Starred{
		value: parse_expr(map_field(m, 'value')) or {
			&Expr(Constant{
				value: NoneValue{}
			})
		}
		ctx:   parse_context(map_field(m, 'ctx'))
		loc:   parse_location(m)
	}
}

// Helper functions
fn parse_optional_expr(raw json2.Any) ?&Expr {
	if raw is json2.Null {
		return none
	}
	m := raw.as_map()
	if m.len == 0 {
		return none
	}
	return parse_expr(m)
}

fn parse_optional_string(raw json2.Any) ?string {
	if raw is json2.Null {
		return none
	}
	s := raw.str()
	if s.len == 0 || s == 'null' {
		return none
	}
	return s
}

// parse_match parses a Match statement node.
fn parse_match(m map[string]json2.Any) Match {
	subject_raw := m['subject'] or { json2.Any(json2.Null{}) }
	subject := parse_expr(subject_raw.as_map()) or {
		&Expr(Name{
			id: '_'
		})
	}
	mut cases := []MatchCase{}
	if cases_raw := m['cases'] {
		for c in cases_raw.as_array() {
			cases << parse_match_case(c.as_map())
		}
	}
	return Match{
		subject: subject
		cases:   cases
		loc:     parse_location(m)
	}
}

// parse_match_case parses one arm of a match statement.
fn parse_match_case(m map[string]json2.Any) MatchCase {
	pattern_raw := m['pattern'] or { json2.Any(json2.Null{}) }
	pattern := parse_match_pattern(pattern_raw.as_map()) or { MatchPattern(MatchAs{}) }
	guard := parse_optional_expr(m['guard'] or { json2.Any(json2.Null{}) })
	mut body := []Stmt{}
	if body_raw := m['body'] {
		for s in body_raw.as_array() {
			if stmt := parse_stmt(s.as_map()) {
				body << stmt
			}
		}
	}
	return MatchCase{
		pattern: pattern
		guard:   guard
		body:    body
		loc:     parse_location(m)
	}
}

// parse_match_pattern parses a match pattern node from the JSON map.
fn parse_match_pattern(m map[string]json2.Any) ?MatchPattern {
	pt := m['node_type'] or { return none }.str()
	match pt {
		'MatchValue' {
			val_raw := m['value'] or { return none }
			val := parse_expr(val_raw.as_map()) or { return none }
			return MatchPattern(MatchValue{
				value: val
				loc:   parse_location(m)
			})
		}
		'MatchSingleton' {
			raw_val := m['value'] or { return none }
			v := if raw_val is bool {
				if raw_val as bool { 'true' } else { 'false' }
			} else if raw_val is json2.Null {
				'none'
			} else {
				s := raw_val.str()
				if s == 'null' {
					'none'
				} else {
					s
				}
			}
			return MatchPattern(MatchSingleton{
				value: v
				loc:   parse_location(m)
			})
		}
		'MatchAs' {
			name := parse_optional_string(m['name'] or { json2.Any(json2.Null{}) })
			mut inner_pat := ?MatchPattern(none)
			if pat_raw := m['pattern'] {
				pm := pat_raw.as_map()
				if pm.len > 0 {
					inner_pat = parse_match_pattern(pm)
				}
			}
			return MatchPattern(MatchAs{
				name:    name
				pattern: &inner_pat
				loc:     parse_location(m)
			})
		}
		'MatchOr' {
			mut pats := []MatchPattern{}
			if pats_raw := m['patterns'] {
				for p in pats_raw.as_array() {
					if mp := parse_match_pattern(p.as_map()) {
						pats << mp
					}
				}
			}
			return MatchPattern(MatchOr{
				patterns: pats
				loc:      parse_location(m)
			})
		}
		'MatchSequence' {
			mut pats := []MatchPattern{}
			if pats_raw := m['patterns'] {
				for p in pats_raw.as_array() {
					if mp := parse_match_pattern(p.as_map()) {
						pats << mp
					}
				}
			}
			return MatchPattern(MatchSequence{
				patterns: pats
				loc:      parse_location(m)
			})
		}
		'MatchStar' {
			name := parse_optional_string(m['name'] or { json2.Any(json2.Null{}) })
			return MatchPattern(MatchStar{
				name: name
				loc:  parse_location(m)
			})
		}
		'MatchMapping' {
			mut keys := []Expr{}
			if keys_raw := m['keys'] {
				for k in keys_raw.as_array() {
					if e := parse_expr(k.as_map()) {
						keys << e
					}
				}
			}
			mut pats := []MatchPattern{}
			if pats_raw := m['patterns'] {
				for p in pats_raw.as_array() {
					if mp := parse_match_pattern(p.as_map()) {
						pats << mp
					}
				}
			}
			rest := parse_optional_string(m['rest'] or { json2.Any(json2.Null{}) })
			return MatchPattern(MatchMapping{
				keys:     keys
				patterns: pats
				rest:     rest
				loc:      parse_location(m)
			})
		}
		'MatchClass' {
			cls_raw := m['cls'] or { return none }
			cls := parse_expr(cls_raw.as_map()) or { return none }
			mut pats := []MatchPattern{}
			if pats_raw := m['patterns'] {
				for p in pats_raw.as_array() {
					if mp := parse_match_pattern(p.as_map()) {
						pats << mp
					}
				}
			}
			mut kwd_attrs := []string{}
			if ka_raw := m['kwd_attrs'] {
				for ka in ka_raw.as_array() {
					kwd_attrs << ka.str()
				}
			}
			mut kwd_patterns := []MatchPattern{}
			if kp_raw := m['kwd_patterns'] {
				for kp in kp_raw.as_array() {
					if mp := parse_match_pattern(kp.as_map()) {
						kwd_patterns << mp
					}
				}
			}
			return MatchPattern(MatchClass{
				cls:          cls
				patterns:     pats
				kwd_attrs:    kwd_attrs
				kwd_patterns: kwd_patterns
				loc:          parse_location(m)
			})
		}
		else {
			return none
		}
	}
}
