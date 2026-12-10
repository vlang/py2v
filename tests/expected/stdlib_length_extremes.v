module main

fn shortest(words []string) string {
	return py2v_length_extreme1(words, false)
}

fn longest(words []string) string {
	return if words.len > 0 { py2v_length_extreme1(words, true) } else { '' }
}

fn py2v_length_extreme1(words []string, longest bool) string {
	if words.len == 0 {
		panic('max/min of an empty sequence')
	}
	mut best := words[0]
	mut length := best.len_utf8()
	for word in words[1..] {
		next := word.len_utf8()
		if (longest && next > length) || (!longest && next < length) {
			best = word
			length = next
		}
	}
	return best
}

fn main() {
	items := ['éé', 'abc', 'xyz', '中中']
	println('${shortest(items)} ${longest(items)}')
	println((longest([])).str() + ' ' + (py2v_length_extreme1(['🐍', 'xx'], true)).str() + ' ' + (py2v_length_extreme1([
		'🐍',
		'xx',
	], false)).str())
}
