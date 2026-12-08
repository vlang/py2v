module pyrt

// The forms translated code uses on a value of unknown type. py2v's functions do not
// return results yet, so a Python exception raised here stops the program with its message.

// item_at is `v[key]`.
pub fn item_at(v Value, key Value) Value {
	return getitem(v, key) or { panic(err) }
}

// set_index is `v[key] = item`.
pub fn set_index(v Value, key Value, item Value) {
	setitem(v, key, item) or { panic(err) }
}

// slice_of is `v[lo:hi]`; a bound that is None is left out.
pub fn slice_of(v Value, lo Value, hi Value) Value {
	return getslice(v, slice_bound(lo), slice_bound(hi), none) or { panic(err) }
}

fn slice_bound(v Value) ?int {
	if v is NoneType {
		return none
	}
	return to_int(v)
}

// plus is `a + b`.
pub fn plus(a Value, b Value) Value {
	return add(a, b) or { panic(err) }
}

// minus is `a - b`.
pub fn minus(a Value, b Value) Value {
	return sub(a, b) or { panic(err) }
}

// times is `a * b`.
pub fn times(a Value, b Value) Value {
	return mul(a, b) or { panic(err) }
}

// over is `a / b`.
pub fn over(a Value, b Value) Value {
	return truediv(a, b) or { panic(err) }
}

// modulo is `a % b`.
pub fn floor_div(a Value, b Value) Value {
	return floordiv(a, b) or { panic(err) }
}

pub fn modulo(a Value, b Value) Value {
	return mod(a, b) or { panic(err) }
}

// either is `a or b`, for its value.
pub fn either(a Value, b Value) Value {
	return if truth(a) { a } else { b }
}

// both is `a and b`, for its value.
pub fn both(a Value, b Value) Value {
	return if truth(a) { b } else { a }
}

// elements is what `for x in v` visits.
pub fn elements(v Value) []Value {
	return iter(v) or { panic(err) }
}

// length is `len(v)`.
pub fn length(v Value) int {
	return len_(v) or { panic(err) }
}

// invoke is `v.name(args)`, for a method of a builtin type.
pub fn invoke(v Value, name string, args ...Value) Value {
	return call_method(v, name, args) or { panic(err) }
}

// has_text is the truth of text that may be None.
pub fn has_text(a ?string) bool {
	return (a or { '' }) != ''
}

// truth_option tests an optional runtime value without evaluating its source twice.
pub fn truth_option[T](value ?T) bool {
	if actual := value {
		return truth(box(actual))
	}
	return false
}

// instance_truth evaluates a value proven always truthy without invoking it.
pub fn instance_truth[T](value T) bool {
	return true
}

// truth_length enforces Python's nonnegative __len__ result for truth tests.
pub fn truth_length(length int) bool {
	if length < 0 {
		panic('__len__() should return >= 0')
	}
	return length != 0
}

// text_or is `a or b` where a may be None and b is text.
pub fn text_or(a ?string, b string) string {
	if found := a {
		if found != '' {
			return found
		}
	}
	return b
}

// first_text is `a or b` where both may be None.
pub fn first_text(a ?string, b ?string) ?string {
	if found := a {
		if found != '' {
			return found
		}
	}
	return b
}

// has is `item in v`.
pub fn has(v Value, item Value) bool {
	return contains(v, item) or { panic(err) }
}

// remove_value deletes the first Python-equal item from a native array of Values.
pub fn remove_value(mut items []Value, item Value) ! {
	index := list_search(items, item, 0, items.len)
	if index < 0 { return raise('ValueError', 'list.remove(x): x not in list') }
	items.delete(index)
}

// to_int gives a runtime value the int type its context declares, raising TypeError otherwise.
pub fn to_int(v Value) int {
	return int(as_int(v) or { panic(err) })
}

// to_exact_int gives a runtime value the int type a parameter declares. A bool is an int to
// Python but prints as True or False, so it raises TypeError instead of becoming 1 or 0.
pub fn to_exact_int(v Value) int {
	if v is bool {
		panic(raise('TypeError', 'expected int, got bool'))
	}
	return to_int(v)
}

// to_float gives a runtime value the float type its context declares, raising TypeError otherwise.
pub fn to_float(v Value) f64 {
	return as_float(v) or { panic(err) }
}

// A declared float result must not silently convert a runtime integer or boolean.
pub fn to_exact_float(v Value) f64 {
	if v is f64 {
		return v
	}
	panic(raise('TypeError', 'expected float, got ${type_name(v)}'))
}

// to_str gives a runtime value the string type its context declares, raising TypeError otherwise.
pub fn to_str(v Value) string {
	return as_str(v) or { panic(err) }
}

// to_bool gives a runtime value the bool type its context declares, raising TypeError otherwise.
pub fn to_bool(v Value) bool {
	return as_bool(v) or { panic(err) }
}

// empty_list and empty_dict are `[]` and `{}` as runtime values.
pub fn empty_list() Value {
	return Value(new_list([]Value{}))
}

// empty_dict is an empty dict as a runtime value.
pub fn empty_dict() Value {
	return Value(new_dict())
}

// fail ends the program on an error no Python code caught: `SystemExit` leaves with its
// code and prints nothing, as the interpreter does; anything else is reported.
@[noreturn]
pub fn fail(err IError) {
	if e := caught(err, 'SystemExit') {
		code := if e.args.len > 0 { e.args[0] } else { none_ }
		if code is i64 {
			exit(int(code))
		}
		if code is int {
			exit(code)
		}
		if code is bool {
			exit(if code { 1 } else { 0 })
		}
		if code is NoneType {
			exit(0)
		}
		eprintln(str(code))
		exit(1)
	}
	if err is PyError {
		message := err.msg()
		eprintln(if message == '' { err.class_name } else { '${err.class_name}: ${message}' })
		exit(1)
	}
	panic(err)
}

// unreachable marks a point generated code cannot reach, where V still asks for a value.
@[noreturn]
pub fn unreachable() {
	panic('py2v: reached code that the Python source cannot reach')
}
