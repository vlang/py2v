module main

fn split_nul(payload string) []string {
	return payload.split('\x00')
}

fn strip_bell(line string) string {
	return py2v_string_replace1(line, '\x07', '', -1)
}

fn has_vertical_tab(ch string) bool {
	return ch.contains('\x0b')
}

fn delimiter() string {
	return '\x1f'
}

fn unit_separator_fields(record string) []string {
	return record.split('\x1f')
}

fn py2v_string_replace1(text string, old string, replacement string, limit i64) string {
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
}

fn main() {
	escape_8bit := 'ÿ'
	raw_text := 'plain text with no control characters'
}
