module main

fn trim(value string, cutset string) string {
	return value.trim(cutset)
}

fn main() {
	println('0123456789'.trim('01289'))
	println('102x012'.trim_left('012'))
	println('102x012'.trim_right('012'))
	println('éêxêé'.trim('é'))
	println('🙂é🙂'.trim('🙂́'))
	println(' abc '.trim(''))
	println('\x1c text '.trim(' \t\n\r\u000b\u000c\u001c\u001d\u001e\u001f\u0085\u00a0\u1680\u2000\u2001\u2002\u2003\u2004\u2005\u2006\u2007\u2008\u2009\u200a\u2028\u2029\u202f\u205f\u3000'))
	println('\x0b text '.trim_left(' \t\n\r\u000b\u000c\u001c\u001d\u001e\u001f\u0085\u00a0\u1680\u2000\u2001\u2002\u2003\u2004\u2005\u2006\u2007\u2008\u2009\u200a\u2028\u2029\u202f\u205f\u3000'))
	println(' text\x0b '.trim_right(' \t\n\r\u000b\u000c\u001c\u001d\u001e\u001f\u0085\u00a0\u1680\u2000\u2001\u2002\u2003\u2004\u2005\u2006\u2007\u2008\u2009\u200a\u2028\u2029\u202f\u205f\u3000'))
	println(trim('🙂abc🙂', '🙂'))
}
