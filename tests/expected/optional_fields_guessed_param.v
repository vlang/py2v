module main

import arrays

pub struct Tree {
pub mut:
	key   int
	left  ?&Tree
	right ?&Tree
}

fn (mut self Tree) init(key int, left ?&Tree, right ?&Tree) {
	self.key = key
	self.left = left
	self.right = right
}

pub fn py2v_new_tree(key int, left ?&Tree, right ?&Tree) &Tree {
	mut py2v_instance := &Tree{}
	py2v_instance.init(key, left, right)
	return py2v_instance
}

pub struct Walker {
pub mut:
	root ?&Tree
	seen int
}

fn (mut self Walker) init(root &Tree) {
	self.root = root
	self.seen = 0
}

fn (mut self Walker) depth(node ?&Tree) int {
	if node == none {
		return 0
	}
	self.seen += 1
	return 1 + (arrays.max([self.depth(node.left), self.depth(node.right)]) or { panic('!') })
}

fn (self Walker) keys(node ?&Tree) string {
	if node == none {
		return ''
	}
	return [[self.keys(node.left), (node.key).str()].join(''), self.keys(node.right)].join('')
}

pub fn py2v_new_walker(root &Tree) Walker {
	mut py2v_instance := Walker{}
	py2v_instance.init(root)
	return py2v_instance
}

fn main_func() {
	mut leaf := py2v_new_tree(1, none, none)
	three := py2v_new_tree(3, none, none)
	two := py2v_new_tree(2, leaf, three)
	seven := py2v_new_tree(7, none, none)
	six := py2v_new_tree(6, none, seven)
	mut root := py2v_new_tree(4, two, six)
	mut walker := py2v_new_walker(root)
	println('${walker.depth(walker.root)} ${walker.seen} ${walker.keys(root)}')
	println((if py2v_same1(py2v_some1(root.left, 'left').left, leaf) { 'True' } else { 'False' }).str() + ' ' + (if py2v_some1(root.right, 'left').left == none {
		'True'
	} else {
		'False'
	}).str() + ' ' + (if py2v_same1(walker.root, root) { 'True' } else { 'False' }).str())
	leaf.key = 0
	py2v_some1(root.right, 'left').left = py2v_new_tree(5, none, none)
	println([(walker.keys(walker.root)).str(),
		(if py2v_some1(py2v_some1(root.left, 'right').right, 'right').right == none {
			'True'
		} else {
			'False'
		}).str()].join(' '))
	walker.root = root.right
	println('${walker.keys(walker.root)} ${walker.depth(walker.root)}')
}

fn py2v_some1[T](value ?&T, attr string) &T {
	return value or {
		flush_stdout()
		eprintln("AttributeError: 'NoneType' object has no attribute '${attr}'")
		exit(1)
	}
}

fn py2v_same1[T](a ?&T, b ?&T) bool {
	x := a or { return b == none }
	y := b or { return false }
	return voidptr(x) == voidptr(y)
}

fn main() {
	main_func()
}
