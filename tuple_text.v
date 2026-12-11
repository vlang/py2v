module main

fn (mut t VTranspiler) scalar_tuple_text(expr Expr, code string, shape string) ?string {
	emitted := t.optional_display_emitted_type(expr)
	if emitted.starts_with('(') || emitted.contains('pyrt.') || emitted.contains('Any') {
		return none
	}
	// Unlowered generator unpacking still emits a closure over boxed pairs.
	if expr is Call && expr.args.len == 1 && expr.args[0] is GeneratorExp
		&& code.starts_with('(fn () [][]Any {') {
		return none
	}
	if shape == 'tuple_empty' {
		return '${t.runtime_helper('int_tuple_text')}(${code})'
	}
	item := shape.all_after('tuple_')
	if item == 'float' {
		t.add_using('strconv')
		t.runtime_helper('float_text')
	}
	if item in ['str', 'result'] || shape.starts_with('dict_') {
		t.request_tuple_quoted_text()
	}
	if item != 'result' {
		t.runtime_helper('${item}_tuple_text')
	}
	helper := if shape.starts_with('tuple_') {
		t.runtime_helper_name('${item}_tuple_text')
	} else {
		t.runtime_helper(shape)
	}
	return '${helper}(${code})'
}

fn (mut t VTranspiler) tuple_format_call(node Call) string {
	parts := (node.args.last() as List).elts
	args := node.args[..node.args.len - 1]
	mut prefix := ['(if true {']
	mut names := []string{cap: args.len}
	mut text := []string{}
	for i, arg in args {
		if t.is_wide_text_source(arg) {
			return t.refuse_wide('tuple formatting of wide-derived text is unproven')
		}
		name := t.new_tmp('format_arg')
		names << name
		value := t.visit_expr(arg)
		used := node.api == '__py2v__.tuple_percent' || parts.any(it is Constant && it.value is int
			&& (it.value as int) == i)
		prefix << if used {
			'\t${name} := ${value}'
		} else if arg is Call {
			// A call can return no V values; run it as a statement.
			'\t${value}'
		} else {
			'\t_ = ${value}'
		}
	}
	if node.api == '__py2v__.tuple_percent' {
		value := names[0]
		mut index := 0
		for part_index, part in parts {
			piece := (part as Constant).value as string
			if part_index % 2 == 0 {
				if piece != '' {
					text << v_string_literal(piece)
				}
			} else if piece == '%%' {
				text << "'%'"
			} else {
				item := '${value}[${index}]'
				if args[0].loc.bool_text == 'tuple_float' {
					t.add_using('strconv')
					text << '${t.runtime_helper('float_text')}(${item})'
				} else if piece == '%r' {
					text << '${t.request_tuple_quoted_text()}(${item})'
				} else {
					text << item
				}
				index++
			}
		}
	} else {
		for part in parts {
			value := (part as Constant).value
			if value is int {
				arg, name := args[value], names[value]
				text << t.bool_container_text(arg, name) or {
					t.native_scalar_text(arg, name) or { text_call(name) }
				}
			} else if value is string && value != '' {
				text << v_string_literal(value)
			}
		}
	}
	prefix << if text.len == 0 { "\t''" } else { '\t' + text.join(' + ') }
	prefix << "} else { '' })"
	return prefix.join('\n')
}

fn (mut t VTranspiler) tuple_text_declaration(kind string, name string) string {
	signature, items := match kind {
		'bool_tuple_text' {
			'(values []bool)', "items := values.map(if it { 'True' } else { 'False' })"
		}
		'runtime_tuple_text' {
			'[T](values []T)', 'mut items := []string{cap: values.len}\n' +
				'\tfor item in values {\n\t\titems << pyrt.repr(pyrt.box(item))\n\t}'
		}
		else {
			render := match kind {
				'float_tuple_text' { '${t.runtime_helper_name('float_text')}(value)' }
				'str_tuple_text' { '${t.runtime_helper_name('tuple_quoted_text')}(value)' }
				else { 'value.str()' }
			}
			'[T](values T)', 'mut items := []string{cap: values.len}\n' +
				'\tfor value in values {\n\t\titems << ${render}\n\t}'
		}
	}
	count := if kind == 'int_tuple_text' { 'values' } else { 'items' }
	return "fn ${name}${signature} string {
	${items}
	trailing := if ${count}.len == 1 { ',' } else { '' }
	return '(' + items.join(', ') + trailing + ')'
}"
}

fn (mut t VTranspiler) tuple_container_declaration(kind string, name string) string {
	item := kind.all_after('tuple_')
	tuple := t.runtime_helper_name(if item == 'result' {
		'tuple_quoted_text'
	} else {
		item + '_tuple_text'
	})
	keys, before, after := if kind.starts_with('dict_') {
		'key, value', '{', '}'
	} else {
		'value', '[', ']'
	}
	key_declaration := if keys.starts_with('key') {
		quote := t.runtime_helper_name('tuple_quoted_text')
		'\n\t\tmut label := key.str()\n' +
			'\t\t\$if K is string { label = ${quote}(key) }\n' +
			"\t\t\$if K is bool { label = if key { 'True' } else { 'False' } }"
	} else {
		''
	}
	label := if key_declaration == '' { '' } else { "label + ': ' + " }
	parameters := if key_declaration == '' { '[T](values T)' } else { '[K, T](values map[K]T)' }
	return "fn ${name}${parameters} string {
	mut items := []string{cap: values.len}
	for ${keys} in values {${key_declaration}
		items << ${label}${tuple}(value)
	}
	return '${before}' + items.join(', ') + '${after}'
}"
}

fn (mut t VTranspiler) request_tuple_quoted_text() string {
	t.add_using('strings')
	t.runtime_helper('tuple_unicode_escape')
	return t.runtime_helper('tuple_quoted_text')
}

fn (mut t VTranspiler) tuple_ascii_text(code string) string {
	t.add_using('strings')
	t.runtime_helper('tuple_unicode_escape')
	return '${t.runtime_helper('tuple_ascii_text')}(${code})'
}

fn tuple_unicode_escape_declaration(name string) string {
	return 'fn ${name}(ch rune) string {\n' + r"
	if ch < 256 { return '\\x${u32(ch):02x}' }
	if ch < 65536 { return '\\u${u32(ch):04x}' }
	return '\\U${u32(ch):08x}'
}"
}

fn (mut t VTranspiler) tuple_ascii_text_declaration(name string) string {
	escape := t.runtime_helper_name('tuple_unicode_escape')
	return "fn ${name}(value string) string {
	mut text := strings.new_builder(value.len)
	for ch in value.runes() {
		if ch < 128 { text.write_rune(ch) } else { text.write_string(${escape}(ch)) }
	}
	return text.str()
}"
}

fn (mut t VTranspiler) tuple_quoted_text_declaration(name string) string {
	source := $embed_file('tuple_nonprintable_ranges.txt').to_string()
	ranges := source.all_after('\n').trim_space().replace('\n', '\n\t\t')
	escape := t.runtime_helper_name('tuple_unicode_escape')
	return 'fn ${name}(value string) string {\n' + r"
	// vfmt off
	ranges := [
		RANGES
	]!
	// vfmt on
	quote := if value.contains(u8(39).ascii_str()) && !value.contains(u8(34).ascii_str()) {
		u8(34)
	} else {
		u8(39)
	}
	mut text := strings.new_builder(value.len + 2)
	text.write_u8(quote)
	for ch in value.runes() {
		if ch == rune(quote) {
			text.write_u8(92)
			text.write_u8(quote)
			continue
		}
		match ch {
			`\\` { text.write_string('\\\\') }
			`\t` { text.write_string('\\t') }
			`\n` { text.write_string('\\n') }
			`\r` { text.write_string('\\r') }
			else {
				mut low := 0
				mut high := ranges.len / 2
				for low < high {
					mid := (low + high) / 2
					if int(ch) > ranges[2 * mid + 1] {
						low = mid + 1
					} else {
						high = mid
					}
				}
				if low == ranges.len / 2 || int(ch) < ranges[2 * low] {
					text.write_rune(ch)
				} else {
					text.write_string(ESCAPE(ch))
				}
			}
		}
	}
	text.write_u8(quote)
	return text.str()
}".replace_each(['RANGES', ranges, 'ESCAPE', escape])
}
