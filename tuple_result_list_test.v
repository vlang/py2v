module main

fn test_boxed_tuple_result_needs_both_tuple_annotation_and_array_storage() {
	mut t := new_transpiler()
	mut callee := Expr(Name{ id: 'pair' })
	mut result := Call{
		func:         &callee
		v_annotation: 'tuple[str, int]'
	}
	assert !t.is_boxed_tuple_result(result)
	t.func_return_types['pair'] = '(string, int)'
	assert !t.is_boxed_tuple_result(result)
	t.func_return_types['pair'] = '[]Any'
	assert t.is_boxed_tuple_result(result)
	result.v_annotation = 'Tuple[str, int]'
	assert t.is_boxed_tuple_result(result)
	for annotation in ['list[Any]', 'tuple[str, float]', 'tuple[int, tuple[str, int]]',
		'tuple[int, ...]', 'tuple[]'] {
		result.v_annotation = annotation
		assert !t.is_boxed_tuple_result(result)
	}
	assert !t.is_boxed_tuple_result(callee)
}
