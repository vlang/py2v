module main

pub struct Probe {
}

fn (self Probe) islower() string {
	return 'own islower'
}

fn (self Probe) isupper(loud bool) bool {
	return loud
}

fn (self Probe) istitle() string {
	return 'own istitle'
}

fn show(flip bool) {
	spaced := if flip { 'hello 123' } else { 'HELLO 123' }
	titled := if flip { 'Hello 123' } else { 'Hello_World' }
	quoted := if flip { "They'Re" } else { '123Abc' }
	shouted := if flip { 'HELLO' } else { 'Hello world' }
	mixed := if flip { 'aB' } else { 'Ab-Cd!' }
	short := if flip { 'A' } else { '' }
	digits := if flip { '123' } else { 'z' }
	println(spaced.str() + ' ' + (if py2v_ascii_islower1(spaced) { 'True' } else { 'False' }).str() + ' ' + (if py2v_ascii_isupper1(spaced) {
		'True'
	} else {
		'False'
	}).str() + ' ' + (if py2v_ascii_istitle1(spaced) { 'True' } else { 'False' }).str())
	println(titled.str() + ' ' + (if py2v_ascii_islower1(titled) { 'True' } else { 'False' }).str() + ' ' + (if py2v_ascii_isupper1(titled) {
		'True'
	} else {
		'False'
	}).str() + ' ' + (if py2v_ascii_istitle1(titled) { 'True' } else { 'False' }).str())
	println(quoted.str() + ' ' + (if py2v_ascii_islower1(quoted) { 'True' } else { 'False' }).str() + ' ' + (if py2v_ascii_isupper1(quoted) {
		'True'
	} else {
		'False'
	}).str() + ' ' + (if py2v_ascii_istitle1(quoted) { 'True' } else { 'False' }).str())
	println(shouted.str() + ' ' + (if py2v_ascii_islower1(shouted) { 'True' } else { 'False' }).str() + ' ' + (if py2v_ascii_isupper1(shouted) {
		'True'
	} else {
		'False'
	}).str() + ' ' + (if py2v_ascii_istitle1(shouted) { 'True' } else { 'False' }).str())
	println(mixed.str() + ' ' + (if py2v_ascii_islower1(mixed) { 'True' } else { 'False' }).str() + ' ' + (if py2v_ascii_isupper1(mixed) {
		'True'
	} else {
		'False'
	}).str() + ' ' + (if py2v_ascii_istitle1(mixed) { 'True' } else { 'False' }).str())
	println(short.str() + ' ' + (if py2v_ascii_islower1(short) { 'True' } else { 'False' }).str() + ' ' + (if py2v_ascii_isupper1(short) {
		'True'
	} else {
		'False'
	}).str() + ' ' + (if py2v_ascii_istitle1(short) { 'True' } else { 'False' }).str())
	println(digits.str() + ' ' + (if py2v_ascii_islower1(digits) { 'True' } else { 'False' }).str() + ' ' + (if py2v_ascii_isupper1(digits) {
		'True'
	} else {
		'False'
	}).str() + ' ' + (if py2v_ascii_istitle1(digits) { 'True' } else { 'False' }).str())
}

fn py2v_ascii_islower1(value string) bool {
	mut has_cased := false
	for b in value {
		if b >= 128 { panic('py2v: islower of non-ASCII text is unsupported') }
		if b >= `A` && b <= `Z` { return false }
		if b >= `a` && b <= `z` { has_cased = true }
	}
	return has_cased
}

fn py2v_ascii_isupper1(value string) bool {
	mut has_cased := false
	for b in value {
		if b >= 128 { panic('py2v: isupper of non-ASCII text is unsupported') }
		if b >= `a` && b <= `z` { return false }
		if b >= `A` && b <= `Z` { has_cased = true }
	}
	return has_cased
}

fn py2v_ascii_istitle1(value string) bool {
	mut has_cased := false
	mut prev_cased := false
	for b in value {
		if b >= 128 { panic('py2v: istitle of non-ASCII text is unsupported') }
		if b >= `A` && b <= `Z` {
			if prev_cased { return false }
			has_cased = true
			prev_cased = true
		} else if b >= `a` && b <= `z` {
			if !prev_cased { return false }
		} else {
			prev_cased = false
		}
	}
	return has_cased
}

fn main() {
	show(true)
	show(false)
	probe := Probe{}
	println([(probe.islower()).str(), (if probe.isupper(true) { 'True' } else { 'False' }).str(),
		(probe.istitle()).str()].join(' '))
}
