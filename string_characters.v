module main

fn (mut t VTranspiler) visit_string_character_method(node Call, name string, obj string) string {
	if name == 'encode' {
		return t.visit_string_encode(node, obj, false)
	}
	if node.args.len != 0 || node.keywords.len != 0 {
		return t.unsupported_site('string_character_arguments', '${name} does not accept arguments', '')
	}
	if name == 'isspace' {
		return '${t.runtime_helper('string_is_space')}(${obj})'
	}
	t.add_using('pyrt')
	call := "pyrt.invoke(pyrt.box(${obj}), '${name}')"
	return if name in ['capitalize', 'upper'] {
		'pyrt.to_str(${call})'
	} else {
		'pyrt.to_bool(${call})'
	}
}

// visit_string_encode lowers `str.encode` with a literal codec and error handler. `exits` is set
// where the frontend found no `try` or `with` in the file: there a strict ASCII or Latin-1 encoding
// can stop the program with CPython's UnicodeEncodeError line, since nothing could catch it.
fn (mut t VTranspiler) visit_string_encode(node Call, obj string, exits bool) string {
	mut values := ['utf-8', 'strict']
	keys := ['encoding', 'errors']
	if node.args.len > 2 {
		return t.unsupported_site('string_encoding', 'encode accepts an encoding and an error handler', '')
	}
	mut operands := node.args.clone()
	mut slots := []int{}
	for i in 0 .. operands.len {
		slots << i
	}
	for kw in node.keywords {
		slot := keys.index(kw.arg or { '' })
		if slot < 0 || slot in slots {
			return t.unsupported_site('string_encoding', 'unknown or duplicate encoding argument', '')
		}
		slots << slot
		operands << kw.value
	}
	for i, arg in operands {
		if arg is Constant {
			if arg.value is string {
				values[slots[i]] = arg.value as string
				continue
			}
		}
		return t.unsupported_site('string_encoding', 'encode needs a literal codec and error handler', '')
	}
	encoding, handler := values[0], values[1]
	if encoding.to_lower() in ['utf-8', 'utf8', 'utf_8'] {
		return '${obj}.bytes()'
	}
	if encoding.to_lower() in ['ascii', 'latin-1', 'latin1', 'latin_1'] {
		maximum := if encoding.to_lower() == 'ascii' { 127 } else { 255 }
		if handler == 'ignore' {
			return '${obj}.runes().filter(it <= ${maximum}).map(u8(it))'
		}
		if handler == 'replace' {
			return '${obj}.runes().map(if it <= ${maximum} { u8(it) } else { u8(63) })'
		}
		if handler == 'strict' && exits {
			codec := if maximum == 127 { 'ascii' } else { 'latin-1' }
			return "${t.runtime_helper('string_encode_strict')}(${obj}, ${maximum}, '${codec}')"
		}
	}
	return t.unsupported_site('string_encoding', 'this codec or error handler needs Python encoding semantics', '')
}
