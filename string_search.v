module main

fn (mut t VTranspiler) visit_string_search(node Call, method string, obj string, args []string) string {
	if node.keywords.len != 0 || args.len !in 1 .. 4 || node.args.any(it is Starred) {
		return t.unsupported_site('string_search_arguments',
			'string search needs a positional needle and at most two slice bounds', '')
	}
	mut bounds := ['0', '9223372036854775807']
	for i in 1 .. node.args.len {
		arg := node.args[i]
		if arg is Constant && arg.value is NoneValue {
			continue
		}
		if arg is Constant && arg.value is bool {
			bounds[i - 1] = if arg.value as bool { '1' } else { '0' }
			continue
		}
		typ := t.emitted_type(arg)
		if (arg is Constant && (arg.value is int || arg.value is i64))
			|| (arg is UnaryOp && arg.op is USub && arg.operand is Constant
			&& ((arg.operand as Constant).value is int || (arg.operand as Constant).value is i64))
			|| (is_v_int_type(typ) && typ != 'u64') {
			bounds[i - 1] = args[i]
			continue
		}
		bounds[i - 1] = '${t.runtime_helper('slice_bound')}(${args[i]})'
	}
	start, end := bounds[0], bounds[1]
	t.runtime_helper('string_search_range')
	if method in ['startswith', 'endswith'] {
		needle := node.args[0]
		suffix := method == 'endswith'
		affix := t.runtime_helper('string_affix')
		if needle !is Tuple {
			// A plain argument keeps Python's order: V would evaluate an array literal first.
			return '${affix}(${obj}, ${args[0]}, ${start}, ${end}, ${suffix})'
		}
		if !needle.elts.all(it is Constant && it.value is string) {
			return t.unsupported_site('string_affix_tuple',
				'the prefix or suffix tuple must contain known strings', '')
		}
		candidates := if needle.elts.len == 0 { '[]string{}' } else { args[0] }
		return '${t.runtime_helper('string_affix_any')}(${obj}, ${candidates}, ${start}, ${end}, ${suffix})'
	}
	if method in ['index', 'rindex'] {
		t.runtime_helper('string_search')
		helper := t.runtime_helper('string_search_index')
		code := '${helper}(${obj}, ${args[0]}, ${start}, ${end}, ${method == 'rindex'})'
		return t.checked_builtin_error(code, node, 'ValueError')
	}
	return "${t.runtime_helper('string_search')}(${obj}, ${args[0]}, ${start}, ${end}, '${method}')"
}

fn (mut t VTranspiler) string_search_declaration(kind string, name string) string {
	range_name := t.runtime_helper_name('string_search_range')
	return match kind {
		'slice_bound' {
			'fn ${name}[T](value T) i64 {\n' + r"
	$if T is bool {
		return if value { i64(1) } else { i64(0) }
	} $else $if T is u64 {
		return if value > u64(9223372036854775807) { i64(9223372036854775807) } else { i64(value) }
	} $else $if T is $int {
		return i64(value)
	} $else {
		$compile_error('py2v_unsupported_slice_bound: integer slice bound required')
	}
}"
		}
		'string_search_range' {
			'fn ${name}(text string, start i64, end i64) (string, int, bool) {\n' + r"
	chars := text.runes()
	size := i64(chars.len)
	left := if start < 0 { start + size } else { start }
	right := if end < 0 { end + size } else { end }
	lo := if left < 0 { 0 } else { left }
	hi := if right < 0 { i64(0) } else if right > size { size } else { right }
	if lo > hi {
		return '', 0, false
	}
	return chars[int(lo)..int(hi)].string(), int(lo), true
}"
		}
		'string_search' {
			'fn ${name}(text string, needle string, start i64, end i64, method string) int {\n' + r"
	window, offset, valid := RANGE(text, start, end)
	if !valid {
		return if method == 'count' { 0 } else { -1 }
	}
	if needle == '' {
		return match method {
			'count' { window.len_utf8() + 1 }
			'rfind' { offset + window.len_utf8() }
			else { offset }
		}
	}
	if method == 'count' {
		return window.count(needle)
	}
	at := if method == 'rfind' {
		window.last_index(needle) or { return -1 }
	} else {
		window.index(needle) or { return -1 }
	}
	return offset + window[..at].len_utf8()
}".replace('RANGE', range_name)
		}
		'string_search_index' {
			search := t.runtime_helper_name('string_search')
			'fn ${name}(text string, needle string, start i64, end i64, reverse bool) !int {\n' + r"
	position := SEARCH(text, needle, start, end, if reverse { 'rfind' } else { 'find' })
	if position < 0 {
		return error('substring not found')
	}
	return position
}".replace('SEARCH', search)
		}
		'string_affix' {
			'fn ${name}(text string, candidate string, start i64, end i64, suffix bool) bool {\n' + r"
	window, _, valid := RANGE(text, start, end)
	if !valid {
		return false
	}
	return if suffix { window.ends_with(candidate) } else { window.starts_with(candidate) }
}".replace('RANGE', range_name)
		}
		else {
			affix := t.runtime_helper_name('string_affix')
			'fn ${name}(text string, candidates []string, start i64, end i64, suffix bool) bool {\n' + r"
	return candidates.any(AFFIX(text, it, start, end, suffix))
}".replace('AFFIX', affix)
		}
	}
}
