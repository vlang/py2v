module main

pub struct Settings {
pub mut:
	level ?int
	name  ?string
	tags  ?[]string
	scale ?f64
}

fn (mut self Settings) init() {
	self.level = none
	self.name = none
	self.tags = none
	self.scale = none
}

pub fn py2v_new_settings() Settings {
	mut py2v_instance := Settings{}
	py2v_instance.init()
	return py2v_instance
}

fn level_text(level ?int) string {
	if level != none && level != 0 {
		return 'level ${level + 1}'
	}
	if !(level != none && level != 0) {
		return 'no level'
	}
	return 'unreachable'
}

fn name_text(name ?string) string {
	return if name != none && name != '' { name.to_upper() } else { 'anonymous' }
}

fn tags_text(tags ?[]string) string {
	if (tags != none && tags.len > 0) && tags[0] != 'skip' {
		return tags.join(',')
	}
	return 'untagged'
}

fn countdown(start ?int) []int {
	mut seen := []int{}
	mut value := start
	for value != none && value != 0 {
		seen << value
		value = if value > 1 { value - 1 } else { none }
	}
	return seen
}

fn describe(settings Settings) string {
	mut parts := []string{}
	if settings.level != none && settings.level != 0 {
		parts << 'level'
	}
	if !(settings.name != none && settings.name != '') {
		parts << 'unnamed'
	}
	if settings.tags != none && settings.tags.len > 0 {
		if settings.level != none && settings.level != 0 {
			parts << 'tagged+level'
		}
	}
	parts << if settings.scale != none && settings.scale != 0.0 { 'scaled' } else { 'unscaled' }
	return parts.join(' ')
}

fn main_func() {
	println('${level_text(none)}, ${level_text(0)}, ${level_text(4)}')
	println('${name_text(none)} ${name_text('')} ${name_text('ann')}')
	empty := []string{}
	skip := ['skip']
	pair := ['a', 'b']
	println('${tags_text(none)} ${tags_text(empty)} ${tags_text(skip)} ${tags_text(pair)}')
	println('${countdown(none)} ${countdown(0)} ${countdown(3)}')
	mut settings := py2v_new_settings()
	println(describe(settings))
	settings.level = 0
	settings.name = ''
	settings.tags = []
	settings.scale = 0.0
	println(describe(settings))
	settings.level = 2
	settings.name = 'x'
	settings.tags = ['t']
	settings.scale = 0.5
	println(describe(settings))
	println('${checked(3)} ${checked(-1)}')
}

fn checked(given int) int {
	local := if given > 0 { given } else { none }
	if local == none {
		return 0
	}
	assert local != 0
	return local + 1
}

fn main() {
	main_func()
}
