module main

fn (mut t VTranspiler) visit_string_edit(node Call, method string, obj string, args []string) string {
	valid_keywords := match method {
		'replace' { ['count'] }
		'split', 'rsplit' { ['sep', 'maxsplit'] }
		'splitlines' { ['keepends'] }
		'expandtabs' { ['tabsize'] }
		else { []string{} }
	}
	parameters := match method {
		'replace' { ['old', 'new', 'count'] }
		'split', 'rsplit' { ['sep', 'maxsplit'] }
		'splitlines' { ['keepends'] }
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
		'split', 'rsplit' {
			limit := code['maxsplit'] or { '-1' }
			from_right := method == 'rsplit'
			sep := values['sep'] or { Expr(Constant{ value: NoneValue{} }) }
			if sep is Constant && sep.value is NoneValue {
				if limit == '-1' && !from_right {
					return '${t.runtime_helper('split_whitespace')}(${obj})'
				}
				return '${t.runtime_helper('string_split_space')}(${obj}, ${limit}, ${from_right})'
			}
			if sep is Constant && sep.value is string && sep.value as string != '' && limit == '-1'
				&& !from_right {
				return '${obj}.split(${code['sep']})'
			}
			split := '${t.runtime_helper('string_split')}(${obj}, ${code['sep']}, ${limit}, ${from_right})'
			return t.checked_builtin_error(split, node, 'ValueError')
		}
		'splitlines' {
			keep := values['keepends'] or { Expr(Constant{ value: false }) }
			keep_code := if keep is Constant && keep.value is NoneValue {
				'false'
			} else if keep is Constant && keep.value is int {
				(keep.value as int != 0).str()
			} else {
				code['keepends'] or { 'false' }
			}
			return '${t.runtime_helper('string_splitlines')}(${obj}, ${keep_code})'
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
		'string_split' {
			'fn ${name}(text string, sep string, limit i64, from_right bool) ![]string {\n' + r"
	if sep == '' {
		return error('empty separator')
	}
	n := if limit < 0 || limit >= i64(text.len) { 0 } else { int(limit) + 1 }
	return if from_right { text.rsplit_nth(sep, n).reverse() } else { text.split_nth(sep, n) }
}"
		}
		'string_split_space' {
			'fn ${name}(text string, limit i64, from_right bool) []string {\n' + r"
	spaces := WHITESPACE.runes()
	mut chars := text.runes()
	if from_right {
		chars.reverse_in_place()
	}
	mut parts := []string{}
	mut i := 0
	for i < chars.len {
		if chars[i] in spaces {
			i++
			continue
		}
		begin := i
		if limit >= 0 && i64(parts.len) >= limit {
			i = chars.len
		} else {
			for i < chars.len && chars[i] !in spaces {
				i++
			}
		}
		part := chars[begin..i].clone()
		parts << if from_right { part.reverse().string() } else { part.string() }
	}
	return if from_right { parts.reverse() } else { parts }
}".replace('WHITESPACE', python_whitespace_cutset)
		}
		'string_splitlines' {
			'fn ${name}(text string, keep bool) []string {\n' + r"
	breaks := '\n\r\u000b\u000c\u001c\u001d\u001e\u0085\u2028\u2029'.runes()
	chars := text.runes()
	mut parts := []string{}
	mut start := 0
	mut i := 0
	for i < chars.len {
		if chars[i] !in breaks {
			i++
			continue
		}
		end := i
		if chars[i] == 13 && i + 1 < chars.len && chars[i + 1] == 10 {
			i++
		}
		i++
		stop := if keep { i } else { end }
		parts << chars[start..stop].string()
		start = i
	}
	if start < chars.len {
		parts << chars[start..].string()
	}
	return parts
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
