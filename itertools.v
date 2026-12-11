module main

// Python's itertools functions as plain V loops. The frontend marks a call with
// `__py2v__.itertools_<function>:<item kind>` only where it is the itertools function
// and its loop is written in the form translated here. A function yielding tuples is
// a V iterator over arrays, read only where a tuple cannot be told from an array. It
// copies its input, as Python does, and yields its arrays in CPython's order one at a
// time, so a loop that stops early does no more work than CPython does.

const itertools_api = '__py2v__.itertools_'

// visit_itertools_call writes the iterator for a marked call.
fn (mut t VTranspiler) visit_itertools_call(node Call) string {
	kind := node.api.all_after(itertools_api).all_before(':')
	if kind == 'count' {
		// visit_for writes the counting loop; the frontend marks no other `count`.
		return 'py2v_unsupported_itertools_count()'
	}
	helper := t.runtime_helper(kind)
	if kind == 'product' {
		pools := node.args.map(t.itertools_pool(it))
		repeat := if node.keywords.len > 0 { t.visit_expr(node.keywords[0].value) } else { '1' }
		if pools.len == 0 {
			return '${helper}([][]int{}, ${repeat})'
		}
		return '${helper}([${pools.join(', ')}], ${repeat})'
	}
	mut args := [t.itertools_pool(node.args[0])]
	if node.args.len > 1 {
		args << t.visit_expr(node.args[1])
	}
	return '${helper}(${args.join(', ')})'
}

// visit_itertools_for_iter evaluates a pool before a size expression that may have
// effects. The C backend need not evaluate V call arguments in source order.
fn (mut t VTranspiler) visit_itertools_for_iter(expr Expr, before map[string]string, mut buf []string) string {
	if expr !is Call {
		return t.visit_for_iter(expr, before)
	}
	call := expr as Call
	if call.args.len != 2
		|| !call.api.starts_with(itertools_api)
		|| call.api.all_after(itertools_api).all_before(':') !in ['permutations',
			'combinations_with_replacement'] {
		return t.visit_for_iter(expr, before)
	}
	inside := t.renamed_idents
	t.renamed_idents = before
	defer { t.renamed_idents = inside }
	size := call.args[1]
	if t.has_wide_args([size]) {
		return t.refuse_wide('itertools size needs a signed integer')
	}
	if _ := literal_signed_integer(size) {
		return t.visit_itertools_call(call)
	}
	helper := t.runtime_helper(call.api.all_after(itertools_api).all_before(':'))
	pool := t.new_tmp('pool')
	buf << '${pool} := ${t.itertools_pool(call.args[0])}'
	return '${helper}(${pool}, ${t.visit_expr(size)})'
}

// itertools_pool is the V array of the items of one iterable argument.
fn (mut t VTranspiler) itertools_pool(arg Expr) string {
	code := t.visit_expr(arg)
	typ := t.infer_expr_type(arg)
	if typ == 'string' {
		return '${as_receiver(code)}.runes().map(it.str())'
	}
	if typ.starts_with('&pyrt.ListRef[') {
		return '${as_receiver(code)}.items'
	}
	return code
}

// itertools_item_type is the V type of the values a marked call yields: the array type
// V has for the first iterable, or else the one the frontend found for its items.
fn (mut t VTranspiler) itertools_item_type(node Call) string {
	item := node.api.all_after(':')
	if node.api.starts_with('${itertools_api}count') {
		return item
	}
	typ := if node.args.len > 0 { t.infer_expr_type(node.args[0]) } else { '' }
	if typ == 'string' || typ.starts_with('[]') {
		return '[]' + typ.trim_string_left('[]')
	}
	if typ.starts_with('&pyrt.ListRef[') {
		return '[]' + typ.all_after('&pyrt.ListRef[').all_before_last(']')
	}
	return '[]' + match item {
		'float' { 'f64' }
		'str' { 'string' }
		else { item }
	}
}

// itertools_count_header opens `for n in count(start, step)` as V's counting loop. The
// counter is the loop name, which the frontend allows nothing else to assign. A start
// whose size is not known grows through the checked addition.
fn (mut t VTranspiler) itertools_count_header(node For, target string, before map[string]string, mut buf []string) {
	call := node.iter as Call
	start := if call.args.len > 0 { t.visit_for_iter(call.args[0], before) } else { '0' }
	step := if call.args.len > 1 { literal_signed_integer(call.args[1]) or { 1 } } else { 1 }
	counter := if target == '_' || target.starts_with('py2v_ident_') {
		t.new_tmp('count_item')
	} else {
		target
	}
	mut known := call.args.len == 0
	if call.args.len > 0 {
		first := call.args[0]
		if value := literal_signed_integer(first) {
			known = value > -(i64(1) << 62) && value < i64(1) << 62
		} else if first is Call && first.func is Name && first.func.id == 'len' {
			known = t.native_integer_bounds(first).low == 0
		}
	}
	next := if !known || step <= -(i64(1) << 32) || step >= i64(1) << 32 {
		'${counter} = ${t.checked_integer('add', [counter, step.str()], call.loc)}'
	} else if step == 1 {
		'${counter}++'
	} else if step < 0 {
		'${counter} -= ${-step}'
	} else {
		'${counter} += ${step}'
	}
	buf << 'for ${counter} := ${start}; ; ${next} {'
	if counter != target && target != '_' {
		buf << '\t${target} := ${counter}'
	}
}

// itertools_helper_declaration declares the iterator `kind` as the function `name` and
// a struct named after it.
fn itertools_helper_declaration(kind string, name string) string {
	typ := name.split('_').map(it.capitalize()).join('')
	code := match kind {
		'permutations' { itertools_permutations.replace('{size_check}', itertools_size_check) }
		'combinations', 'combinations_with_replacement' {
			replacement := kind == 'combinations_with_replacement'
			itertools_combinations.replace_each([
				'{negative}',
				if replacement { 'r cannot be negative' } else { 'r must be non-negative' },
				'{size_check}',
				if replacement { itertools_size_check } else { '' },
				'{init}',
				if replacement { '' } else { ', init: index' },
				'{empty}',
				if replacement { 'items.len == 0 && r > 0' } else { 'r > items.len' },
				'{limit}',
				if replacement { 'n - 1' } else { 'i + n - r' },
				'{advance}',
				if replacement { 'c.indices[i]' } else { 'c.indices[j - 1] + 1' },
			])
		}
		'product' { itertools_product }
		else { panic('py2v has no itertools helper ${kind}') }
	}
	return code.replace('{name}', name).replace('{type}', typ)
}

const itertools_size_check = "\tif i64(r) > i64(9223372036854775807) / i64(sizeof(int)) {\n\t\tpanic('MemoryError')\n\t}\n"

const itertools_permutations = r"struct {type}[T] {
	pool []T
	r    int
mut:
	indices []int
	cycles  []int
	started bool
	done    bool
}

fn {name}[T](items []T, size ...int) {type}[T] {
	r := if size.len > 0 { size[0] } else { items.len }
	if r < 0 {
		panic('ValueError: r must be non-negative')
	}
{size_check}	return {type}[T]{
		pool:    items.clone()
		r:       r
		indices: []int{len: items.len, init: index}
		cycles:  []int{len: r, init: items.len - index}
		done:    r > items.len
	}
}

fn (mut c {type}[T]) next() ?[]T {
	if c.done {
		return none
	}
	if c.started {
		n := c.pool.len
		mut i := c.r - 1
		for i >= 0 {
			c.cycles[i]--
			if c.cycles[i] > 0 {
				j := n - c.cycles[i]
				c.indices[i], c.indices[j] = c.indices[j], c.indices[i]
				break
			}
			first := c.indices[i]
			c.indices.delete(i)
			c.indices << first
			c.cycles[i] = n - i
			i--
		}
		if i < 0 {
			c.done = true
			return none
		}
	}
	c.started = true
	return c.indices[..c.r].map(c.pool[it])
}"

const itertools_combinations = r"struct {type}[T] {
	pool []T
mut:
	indices []int
	started bool
	done    bool
}

fn {name}[T](items []T, r int) {type}[T] {
	if r < 0 {
		panic('ValueError: {negative}')
	}
{size_check}	return {type}[T]{
		pool:    items.clone()
		indices: []int{len: r{init}}
		done:    {empty}
	}
}

fn (mut c {type}[T]) next() ?[]T {
	if c.done {
		return none
	}
	if c.started {
		n, r := c.pool.len, c.indices.len
		mut i := r - 1
		for i >= 0 && c.indices[i] == {limit} {
			i--
		}
		if i < 0 {
			c.done = true
			return none
		}
		c.indices[i]++
		for j in i + 1 .. r {
			c.indices[j] = {advance}
		}
	}
	c.started = true
	return c.indices.map(c.pool[it])
}"

const itertools_product = r"struct {type}[T] {
	pools [][]T
mut:
	indices []int
	started bool
	done    bool
}

fn {name}[T](pools [][]T, repeat int) {type}[T] {
	if repeat < 0 {
		panic('ValueError: repeat argument cannot be negative')
	}
	mut copies := [][]T{}
	for _ in 0 .. repeat {
		for pool in pools {
			copies << pool.clone()
		}
	}
	return {type}[T]{
		pools:   copies
		indices: []int{len: copies.len}
		done:    copies.any(it.len == 0)
	}
}

fn (mut c {type}[T]) next() ?[]T {
	if c.done {
		return none
	}
	if c.started {
		mut i := c.pools.len - 1
		for i >= 0 {
			c.indices[i]++
			if c.indices[i] < c.pools[i].len {
				break
			}
			c.indices[i] = 0
			i--
		}
		if i < 0 {
			c.done = true
			return none
		}
	}
	c.started = true
	return []T{len: c.pools.len, init: c.pools[index][c.indices[index]]}
}"
