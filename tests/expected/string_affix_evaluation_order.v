module main

fn recv() string {
	println('recv')
	return 'éa'
}

fn needle() string {
	println('needle')
	return 'é'
}

fn start() int {
	println('start')
	return 0
}

fn py2v_string_search_range1(text string, start i64, end i64) (string, int, bool) {
	chars := text.runes()
	size := i64(chars.len)
	left := if start < 0 { start + size } else { start }
	right := if end < 0 { end + size } else { end }
	lo := if left < 0 { 0 } else { left }
	hi := if right < 0 {
		i64(0)
	} else if right > size {
		size
	} else {
		right
	}
	if lo > hi {
		return '', 0, false
	}
	return chars[int(lo)..int(hi)].string(), int(lo), true
}

fn py2v_string_affix1(text string, candidate string, start i64, end i64, suffix bool) bool {
	window, _, valid := py2v_string_search_range1(text, start, end)
	if !valid {
		return false
	}
	return if suffix { window.ends_with(candidate) } else { window.starts_with(candidate) }
}

fn py2v_string_affix_any1(text string, candidates []string, start i64, end i64, suffix bool) bool {
	return candidates.any(py2v_string_affix1(text, it, start, end, suffix))
}

fn main() {
	println(if py2v_string_affix1(recv(), needle(), start(), 9223372036854775807, false) {
		'True'
	} else {
		'False'
	})
	println(if py2v_string_affix1(recv(), needle(), 0, 9223372036854775807, true) {
		'True'
	} else {
		'False'
	})
	println(if py2v_string_affix_any1(recv(), ['x', 'é'], start(), 9223372036854775807, false) {
		'True'
	} else {
		'False'
	})
}
