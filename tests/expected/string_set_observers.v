module main

fn vowel_count(value string) int {
	vowels := py2v_distinct1('aeiouAEIOU'.split(''))
	mut count := 0
	for ch in value.split('') {
		if (ch in vowels) {
			count = py2v_integer_add1(count, 1, 'string_set_observers.py:6', 'addition')
		}
	}
	return count
}

fn has_exact_letters(value string) bool {
	return py2v_distinct1(value.runes()).sorted() == py2v_distinct1('aé🙂'.runes()).sorted()
}

fn py2v_distinct1[T](a []T) []T {
	mut b := []T{cap: a.len}
	for v in a {
		if v !in b {
			b << v
		}
	}
	return b
}

@[noreturn]
fn py2v_integer_overflow1(site string, operation string) {
	flush_stdout()
	eprintln('py2v_integer_overflow: ${site}: ${operation} exceeds the V int range')
	exit(1)
}

@[inline]
fn py2v_integer_add1(a int, b int, site string, operation string) int {
	max := int(9223372036854775807)
	min := -max - 1
	if (b > 0 && a > max - b) || (b < 0 && a < min - b) { py2v_integer_overflow1(site, operation) }
	return a + b
}

fn main() {
	println(vowel_count('Hello'))
	println(if has_exact_letters('🙂éaa') { 'True' } else { 'False' })
	println(if has_exact_letters('éaaa') { 'True' } else { 'False' })
}
