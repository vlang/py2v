module main

import pyrt

fn summary(state map[string]bool) string {
	return 'state ' + py2v_container_text1(state)
}

fn py2v_quoted_text1(value string) string {
	return pyrt.repr(value)
}

fn py2v_container_text1[T](value T) string {
	$if T is bool {
		return if value { 'True' } else { 'False' }
	} $else $if T is int || T is i64 || T is u64 {
		return value.str()
	} $else $if T is string {
		return py2v_quoted_text1(value)
	} $else $if T is $array {
		mut items := []string{cap: value.len}
		for item in value {
			items << py2v_container_text1(item)
		}
		return '[' + items.join(', ') + ']'
	} $else $if T is $map {
		mut items := []string{cap: value.len}
		for key, item in value {
			items << py2v_container_text1(key) + ': ' + py2v_container_text1(item)
		}
		return '{' + items.join(', ') + '}'
	} $else {
		$compile_error('py2v_unsupported_container_text: Python text of a list or dict needs bool, int or str items')
	}
}

fn main() {
	marks := {
		"it's":        true
		'say \"hi\"':  false
		'back\\slash': true
	}
	println(py2v_container_text1(marks))
	println(('${py2v_container_text1(marks)}').str() + ' ' + ('${py2v_container_text1(marks)}').str())
	println(summary(map[string]bool{
		'on': true
	}))
	groups := map[string][]bool{
		'a': [true]
		'b': []
		'c': [false, true]
	}
	println((py2v_container_text1(groups)).str() + ' ' + ('${py2v_container_text1(groups)}').str())
	println(py2v_container_text1((fn () map[string]bool {
		mut result := map[string]bool{}
		for w in ['x', 'yy'] {
			result[w] = w.len_utf8() > 1
		}
		return result
	}())))
}
