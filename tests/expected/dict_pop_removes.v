module main

pub struct Store {
pub mut:
	data map[string]int
}

fn (mut self Store) init() {
	self.data = map[string]int{
		'x': 1
		'y': 2
	}
}

fn (mut self Store) take(k string) int {
	return py2v_dict_pop1[string, int](mut self.data, k)
}

pub fn py2v_new_store() Store {
	mut py2v_instance := Store{}
	py2v_instance.init()
	return py2v_instance
}

pub struct Shelf {
pub mut:
	label string
}

fn (mut self Shelf) init() {
	self.label = 'shelf'
}

fn (self Shelf) pop(key string) string {
	return self.label + ':' + key
}

pub fn py2v_new_shelf() Shelf {
	mut py2v_instance := Shelf{}
	py2v_instance.init()
	return py2v_instance
}

fn take(mut d map[string]int, k string) int {
	return py2v_dict_pop1[string, int](mut d, k)
}

fn main_func() {
	mut counts := map[string]int{
		'a': 1
		'b': 2
		'c': 3
	}
	key := 'a'
	first := py2v_dict_pop1[string, int](mut counts, key)
	println(first.str() + ' ' + (counts.len).str() + ' ' + (if (key in counts) {
		'True'
	} else {
		'False'
	}).str())
	println([(py2v_dict_pop_default1[string, int](mut counts, 'b', 99)).str(),
		(py2v_dict_pop_default1[string, int](mut counts, 'zz', 99)).str(), (counts.len).str(),
		(if ('b' in counts) { 'True' } else { 'False' }).str()].join(' '))
	mut names := map[string]string{
		'k': 'v'
	}
	println([(py2v_dict_pop_default1[string, string](mut names, 'k', 'none')).str(),
		(py2v_dict_pop_default1[string, string](mut names, 'k', 'none')).str(), (names.len).str()].join(' '))
	names['q'] = 'w'
	names.delete('q')
	println((names.len).str() + ' ' + (if ('q' in names) { 'True' } else { 'False' }).str())
	mut opt_counts := map[string]int{
		'a': 1
	}
	got_opt := py2v_dict_pop_opt1[string, int](mut opt_counts, 'a')
	println([(py2v_optional_text1(got_opt)).str(),
		(py2v_optional_text1(py2v_dict_pop_opt1[string, int](mut opt_counts, 'b'))).str(),
		(opt_counts.len).str()].join(' '))
	println([(take(mut counts, 'c')).str(), (counts.len).str(), counts.str()].join(' '))
	mut store := py2v_new_store()
	println([(store.take('x')).str(), (store.data.len).str(),
		(if ('x' in store.data) { 'True' } else { 'False' }).str()].join(' '))
	println(py2v_new_shelf().pop('key'))
}

fn py2v_dict_pop1[K, V](mut items map[K]V, key K) V {
	if key !in items {
		panic('KeyError')
	}
	val := items[key]
	items.delete(key)
	return val
}

fn py2v_dict_pop_default1[K, V](mut items map[K]V, key K, default_val V) V {
	if key !in items {
		return default_val
	}
	val := items[key]
	items.delete(key)
	return val
}

fn py2v_dict_pop_opt1[K, V](mut items map[K]V, key K) ?V {
	if key !in items {
		return none
	}
	val := items[key]
	items.delete(key)
	return val
}

fn py2v_optional_text1[T](value T) string {
	$if T is $option {
		return if v := value { py2v_optional_text1(v) } else { 'None' }
	} $else $if T is $pointer {
		return py2v_optional_text1(*value)
	} $else $if T is $array {
		mut items := []string{cap: value.len}
		for item in value {
			items << py2v_optional_repr1(item)
		}
		return '[' + items.join(', ') + ']'
	} $else $if T is $map {
		mut items := []string{cap: value.len}
		for key, item in value {
			items << py2v_optional_repr1(key) + ': ' + py2v_optional_repr1(item)
		}
		return '{' + items.join(', ') + '}'
	} $else $if T is bool {
		return if value { 'True' } else { 'False' }
	} $else $if T is $float {
		return py2v_float_text1(value)
	} $else $if T is string {
		return value
	} $else {
		$for method in T.methods {
			$if method.name == 'str' {
				return value.str()
			}
		}
		$for method in T.methods {
			$if method.name == 'py2v_dunder_repr' {
				return value.py2v_dunder_repr()
			}
		}
		$if T is $struct {
			flush_stdout()
			eprintln('py2v unsupported: default Python object representation requires runtime identity')
			exit(1)
		}
		return value.str()
	}
}

fn main() {
	main_func()
}
