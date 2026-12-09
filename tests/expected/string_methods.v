module main

fn main_func() {
	s := '  hello world  '
	stripped := s.trim(' \t\n\r\u000b\u000c\u001c\u001d\u001e\u001f\u0085\u00a0\u1680\u2000\u2001\u2002\u2003\u2004\u2005\u2006\u2007\u2008\u2009\u200a\u2028\u2029\u202f\u205f\u3000')
	println(stripped)
	words := 'one,two,three'.split(',')
	println(words)
	joined := ['a', 'b', 'c'].join('-')
	println(joined)
	println('hello'.to_upper())
	println('WORLD'.to_lower())
	replaced := 'hello'.replace('l', 'x')
	println(replaced)
}

fn main() {
	main_func()
}
