module main

import pyrt.hashlib
import os
import pyrt.subprocess
import pyrt.base64
import pyrt.uuid
import pyrt

// TODO(py2v): no V equivalent for import uuid
// Provide one in python_to_v_import (types.v) or port the module.

fn digest(text string) string {
	h := hashlib.sha256([]u8{})
	h.update(text.bytes())
	return h.hexdigest()
}

fn run_echo_py(word string) !string {
	result := subprocess.run(['echo', word], capture_output: true, text: true)!
	if result.returncode != 0 {
		return 'failed: ' + result.stderr_text()
	}
	return result.stdout_text().trim(' \t\n\r\u000b\u000c\u001c\u001d\u001e\u001f\u0085\u00a0\u1680\u2000\u2001\u2002\u2003\u2004\u2005\u2006\u2007\u2008\u2009\u200a\u2028\u2029\u202f\u205f\u3000')
}

fn main_func_py() ! {
	println(digest('hello'))
	println(hashlib.md5([u8(0x61), 0x62, 0x63]).hexdigest())
	println(run_echo_py('hi')!)
	println(base64.b64encode([u8(0x68), 0x65, 0x6c, 0x6c, 0x6f]).bytestr())
	println((uuid.uuid4()!).str().len_utf8())
}

fn py2v_entry1() ! {
	main_func_py()!
}

fn main() {
	py2v_entry1() or { pyrt.fail(err) }
}
