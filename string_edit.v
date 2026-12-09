module main

fn (mut t VTranspiler) visit_string_edit(node Call, method string, obj string, args []string) string {
	valid_keywords := match method {
		'replace' { ['count'] }
		'expandtabs' { ['tabsize'] }
		else { []string{} }
	}
	parameters := match method {
		'replace' { ['old', 'new', 'count'] }
		'expandtabs' { ['tabsize'] }
		else { ['width', 'fill'] }
	}
	required := match method {
		'replace' { 2 }
		'ljust', 'rjust' { 1 }
		else { 0 }
	}
	if node.args.len < required || args.len > parameters.len || node.args.any(it is Starred) {
		return t.unsupported_site('string_method_arguments', 'unsupported ${method} argument shape', '')
	}
	mut values := map[string]Expr{}
	mut code := map[string]string{}
	for i, arg in node.args {
		values[parameters[i]] = arg
		code[parameters[i]] = args[i]
	}
	mut last := args.len - 1
	for kw in node.keywords {
		key := kw.arg or { '' }
		slot := parameters.index(key)
		if key !in valid_keywords || slot <= last {
			return t.unsupported_site('string_method_arguments',
				'unsupported ${method} keyword binding or evaluation order', '')
		}
		last = slot
		values[key] = kw.value
		code[key] = t.visit_expr(kw.value)
	}
	match method {
		'replace' {
			return '${t.runtime_helper('string_replace')}(${obj}, ${code['old']}, ${code['new']}, ${code['count'] or { '-1' }})'
		}
		'expandtabs' {
			return '${t.runtime_helper('string_expandtabs')}(${obj}, ${code['tabsize'] or { '8' }})'
		}
		else {
			return '${t.runtime_helper('string_center')}(${obj}, ${code['width']}, ${code['fill'] or { "' '" }}, ${if method == 'ljust' {
				-1
			} else {
				1
			}})'
		}
	}
}

fn string_edit_declaration(kind string, name string) string {
	return match kind {
		'string_replace' {
			'fn ${name}(text string, old string, replacement string, limit i64) string {\n' + r"
	if old == '' {
		mut parts := []string{}
		for i, ch in text.runes() {
			if limit < 0 || i64(i) < limit {
				parts << replacement
			}
			parts << ch.str()
		}
		if limit < 0 || i64(text.len_utf8()) < limit {
			parts << replacement
		}
		return parts.join('')
	}
	if limit < 0 {
		return text.replace(old, replacement)
	}
	mut parts := []string{}
	mut offset := 0
	for i64(parts.len / 2) < limit {
		match_at := text.index_after(old, offset) or { break }
		parts << text[offset..match_at]
		parts << replacement
		offset = match_at + old.len
	}
	parts << text[offset..]
	return parts.join('')
}"
		}
		else {
			'fn ${name}(text string, width int) string {\n' + r"
	mut parts := []string{}
	mut column := 0
	for ch in text.runes() {
		if ch == 9 {
			if width > 0 {
				padding := width - column % width
				parts << ' '.repeat(padding)
				column = 0
			}
		} else {
			parts << ch.str()
			column = if ch == 10 || ch == 13 { 0 } else { column + 1 }
		}
	}
	return parts.join('')
}"
		}
	}
}
