module main

pub struct Book {
}

fn (self Book) title() string {
	return 'custom shelf'
}

pub struct Volume {
}

fn (self Volume) title(extra string) string {
	return extra
}

fn titled(text string) string {
	return py2v_ascii_title1(text)
}

fn py2v_ascii_title1(value string) string {
	mut bytes := value.bytes()
	mut in_cased := false
	for i, b in bytes {
		if b >= 128 { panic('py2v: title of non-ASCII text is unsupported') }
		if b.is_letter() {
			if !in_cased {
				if b >= `a` && b <= `z` { bytes[i] = b - 32 }
			} else if b >= `A` && b <= `Z` {
				bytes[i] = b + 32
			}
			in_cased = true
		} else {
			in_cased = false
		}
	}
	return bytes.bytestr()
}

fn main() {
	println(titled('hELLO wORLD'))
	println(titled("they're ok"))
	println(titled('123abc DEF_ghi-jKl'))
	println(titled(''))
	println(titled('   '))
	println(titled('A'))
	println(titled('a'))
	book := Book{}
	println(book.title())
	println(Volume{}.title('kept'))
}
