module main

import os
import pyrt.pathlib
import pyrt.pyos
import pyrt

fn data_file(base pathlib.Path, name string) pathlib.Path {
	return base.joinpath('data').joinpath(name)
}

fn describe(p pathlib.Path) string {
	return '${p.name()} in ${p.parent().name()} (${p.suffix()}, ${p.stem()})'
}

fn main_func_py() ! {
	root := pathlib.new_path(pyos.environ_get('TMPDIR', '/tmp')).joinpath('py2v_pathlib_runtime')
	target := data_file(root, 'notes.txt')
	println(if target.exists() { 'True' } else { 'False' })
	target.parent().mkdir(parents: true, exist_ok: true)!
	target.write_text('hello\n')!
	println((if target.exists() { 'True' } else { 'False' }).str() + ' ' + (if target.is_file() {
		'True'
	} else {
		'False'
	}).str() + ' ' + (if target.parent().is_dir() { 'True' } else { 'False' }).str())
	println(target.read_text()!.trim(' \t\n\r\u000b\u000c\u001c\u001d\u001e\u001f\u0085\u00a0\u1680\u2000\u2001\u2002\u2003\u2004\u2005\u2006\u2007\u2008\u2009\u200a\u2028\u2029\u202f\u205f\u3000'))
	println(describe(target))
	other := target.with_suffix('.bak')!
	other.write_text('x')!
	names := (target.parent().iterdir() or { pyrt.fail(err) }).map(it.name()).sorted()
	println(names)
	println(target.parent().glob('*.txt')!.clone().len)
	println(if py2v_string_affix1(target.str(), 'notes.txt', 0, 9223372036854775807, true) {
		'True'
	} else {
		'False'
	})
	other.unlink()!
	println(if other.exists() { 'True' } else { 'False' })
	target.unlink()!
	target.parent().rmdir()!
	root.rmdir()!
	println(if root.exists() { 'True' } else { 'False' })
	home := pathlib.home()
	println(if home.is_absolute() { 'True' } else { 'False' })
}

fn py2v_string_search_range1(text string, start i64, end i64) (string, int, bool) {
	chars := text.runes()
	size := i64(chars.len)
	left := if start < 0 { start + size } else { start }
	right := if end < 0 { end + size } else { end }
	lo := if left < 0 { 0 } else { left }
	hi := if right < 0 {
		i64(0)
	} else if right > size {
		size
	} else {
		right
	}
	if lo > hi {
		return '', 0, false
	}
	return chars[int(lo)..int(hi)].string(), int(lo), true
}

fn py2v_string_affix1(text string, candidate string, start i64, end i64, suffix bool) bool {
	window, _, valid := py2v_string_search_range1(text, start, end)
	if !valid {
		return false
	}
	return if suffix { window.ends_with(candidate) } else { window.starts_with(candidate) }
}

fn py2v_entry1() ! {
	main_func_py()!
}

fn main() {
	py2v_entry1() or { pyrt.fail(err) }
}
