module main

fn take_three(mut values []int) int {
	first := py2v_list_pop1[int](mut values, 0)
	second := py2v_list_pop1[int](mut values, 0)
	third := py2v_list_pop1[int](mut values, 0)
	return int(first + second) + third
}

fn py2v_list_pop1[T](mut items []T, index int) T {
	position := if index < 0 { items.len + index } else { index }
	if position < 0 || position >= items.len {
		message := if items.len == 0 { 'pop from empty list' } else { 'pop index out of range' }
		flush_stdout()
		eprintln('IndexError: ' + message)
		exit(1)
	}
	value := items[position]
	items.delete(position)
	return value
}

fn main() {
	take_three(mut [1, 2])
}
