module main

fn digits(text string) {
	println(text.trim('01289'))
	println(text.trim_left('012'))
	println(text.trim_right('012'))
}

fn accents(text string) {
	println(text.trim('é'))
	println(text.trim('🙂́'))
	println(text.trim(''))
}

fn spaces(text string) {
	println(text.trim(' \t\n\r\u000b\u000c\u001c\u001d\u001e\u001f\u0085\u00a0\u1680\u2000\u2001\u2002\u2003\u2004\u2005\u2006\u2007\u2008\u2009\u200a\u2028\u2029\u202f\u205f\u3000'))
	println(text.trim_left(' \t\n\r\u000b\u000c\u001c\u001d\u001e\u001f\u0085\u00a0\u1680\u2000\u2001\u2002\u2003\u2004\u2005\u2006\u2007\u2008\u2009\u200a\u2028\u2029\u202f\u205f\u3000'))
	println(text.trim_right(' \t\n\r\u000b\u000c\u001c\u001d\u001e\u001f\u0085\u00a0\u1680\u2000\u2001\u2002\u2003\u2004\u2005\u2006\u2007\u2008\u2009\u200a\u2028\u2029\u202f\u205f\u3000'))
}

fn main() {
	digits('0123456789')
	digits('102x012')
	accents('éêxêé')
	accents('🙂é🙂')
	accents(' abc ')
	spaces('\x1c text ')
	spaces('\x0b text ')
	spaces(' text\x0b ')
}
