module main

const rates = map[string]f64{
	'km/h': 1.0
	'mph':  1.609344
	'm/s':  3.6
}

fn choices() string {
	return 'Units: ${rates.keys().join(', ')}'
}

fn labels(items map[string]int) string {
	return items.keys().join('|')
}

fn main() {
	println(choices())
	println(labels(map[string]int{
		'third':  3
		'first':  1
		'second': 2
	}))
	empty := map[string]int{}
	println(labels(empty))
	println(labels(map[string]int{
		'solo': 1
	}))
	mut cities := {
		'Tokyo':  1
		'Berlin': 2
	}
	cities['Tokyo'] = 3
	println(cities.keys().join('→'))
	println('a.b')
	words := ['east', 'west']
	println(words.join('/'))
	options := map[string]string{}
	println(words.join('|'))
	println(options.len)
}
