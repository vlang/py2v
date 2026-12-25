module main

import os
import strconv

// The transpiler and the JSON decoder walk the AST by recursion: about 70 nested blocks or 200
// levels of one expression overflow the main thread's stack. The work runs on a thread with a
// larger one instead (V's generated C takes the size of its threads' stacks from this macro).
// 64 MiB is twice the smallest size tested to be enough: an `elif` chain of 250 branches, close
// to the longest the decoder's nesting limit lets through, translates with 32 MiB and overflows
// with 16.
#flag -DV_THREAD_STACK_SIZE=67108864

fn main() {
	work := spawn run()
	work.wait()
}

fn run() {
	args := os.args[1..]

	if args.len == 0 {
		print_usage()
		exit(1)
	}

	// Parse arguments
	mut input_file := ''
	mut output_file := ''
	mut module_name := 'main'
	mut package_root := '' // Python package dir to translate as one project
	mut do_check := false
	mut jobs := default_check_jobs()
	mut i := 0

	for i < args.len {
		arg := args[i]
		if arg == '-o' && i + 1 < args.len {
			output_file = args[i + 1]
			i += 2
		} else if arg == '--package' && i + 1 < args.len {
			package_root = args[i + 1]
			i += 2
		} else if arg == '--module-name' && i + 1 < args.len {
			module_name = sanitize_module_name(args[i + 1])
			i += 2
		} else if arg == '--check' {
			do_check = true
			i++
		} else if arg == '--jobs' && i + 1 < args.len {
			jobs = parse_jobs(args[i + 1])
			i += 2
		} else if arg == '-h' || arg == '--help' {
			print_usage()
			exit(0)
		} else if !arg.starts_with('-') {
			input_file = arg
			i++
		} else {
			eprintln('Unknown option: ${arg}')
			exit(1)
		}
	}

	if input_file == '' && package_root == '' {
		eprintln('Error: No input file or --package specified')
		exit(1)
	}
	if output_file != '' && package_root == '' {
		module_name = module_name_from_output_path(output_file)
	}

	// Get the directory where this executable is located
	exe_path := os.executable()
	exe_dir := os.dir(exe_path)

	// Try to find ast_dump.py relative to executable, then fall back to common locations
	mut ast_dump_paths := []string{}
	ast_dump_paths << os.join_path(exe_dir, 'frontend', 'ast_dump.py')
	ast_dump_paths << os.join_path(exe_dir, '..', 'py2v', 'frontend', 'ast_dump.py')
	ast_dump_paths << os.join_path(os.getwd(), 'py2v', 'frontend', 'ast_dump.py')

	mut ast_dump_path := ''
	for path in ast_dump_paths {
		if os.exists(path) {
			ast_dump_path = path
			break
		}
	}

	if ast_dump_path == '' {
		eprintln('Error: Could not find ast_dump.py')
		eprintln('Looked in:')
		for path in ast_dump_paths {
			eprintln('  ${path}')
		}
		exit(1)
	}

	// Multi-module project mode: translate a whole Python package, wiring
	// cross-module imports to V modules.
	python_cmd := $if windows { 'python' } $else { 'python3' }
	if package_root != '' {
		ast_dump_dir := os.dir(ast_dump_path)
		out_root := if output_file != '' { output_file } else { 'out' }
		skipped := translate_package(python_cmd, os.join_path(ast_dump_dir, 'ast_dump.py'),
			package_root, out_root) or {
			eprintln('error: ${err}')
			exit(1)
		}
		if skipped.len > 0 {
			eprintln('Skipped ${skipped.len} file(s) that could not be translated:')
			for s in skipped {
				eprintln('  ${s}')
			}
		}
		if do_check {
			modules := check_module_names(out_root) or { panic(err) }
			if modules.len == 0 {
				eprintln('check: no generated V modules under ${out_root}')
				exit(1)
			}
			results := check_v_modules(out_root, modules, jobs)
			println(check_report(results))
			eprintln(check_summary(results))
			for r in check_worst(results, worst_report_limit) {
				if r.error_count > 0 {
					eprintln('  ${r.module_name}: ${r.error_count} errors, first: ' +
						'${r.first_file}: ${r.first_error}')
				}
			}
			for r in results {
				if r.error_count > 0 {
					exit(1)
				}
			}
		}
		if skipped.len > 0 {
			exit(1)
		}
		return
	}

	// Run Python frontend to get JSON AST
	// exec_opt returns an error that holds the frontend's output when it exits non-zero.
	result := os.exec_opt([python_cmd, ast_dump_path, input_file]) or {
		eprintln('Error running Python frontend:')
		eprintln(err.msg().trim_space())
		exit(1)
	}

	json_ast := result.output

	// Parse JSON AST
	ast := parse_ast(json_ast) or {
		eprintln('Error parsing AST: ${err}')
		exit(1)
	}

	// Transpile to V
	mut transpiler := new_transpiler()
	transpiler.module_name = module_name
	transpiler.source_file = os.file_name(input_file)
	v_code := transpiler.visit_module(ast)

	// Format with vfmt
	formatted_code := format_v_code(v_code)

	// Output
	if output_file != '' {
		os.write_file(output_file, formatted_code) or {
			eprintln('Error writing output file: ${err}')
			exit(1)
		}
		eprintln('Wrote ${output_file}')
	} else {
		print(formatted_code)
	}

	if do_check {
		// Without -o the code only exists on stdout, so check a scratch copy.
		// It needs a directory of its own: V treats the working folder as the
		// project root and would compile every other .v file sitting in the
		// system temp directory alongside it.
		mut scratch := ''
		mut target := output_file
		if target == '' {
			scratch = os.join_path(os.vtmp_dir(), 'py2v_check_${os.getpid()}')
			os.mkdir_all(scratch) or {
				eprintln('Error creating check directory: ${err}')
				exit(1)
			}
			target = os.join_path(scratch, 'main.v')
			os.write_file(target, formatted_code) or {
				eprintln('Error writing check target: ${err}')
				os.rmdir_all(scratch) or {}
				exit(1)
			}
		}
		results := [check_v_file(os.abs_path(target))]
		// Removed here, not in a `defer`: `exit` below skips deferred blocks, and
		// a failed check would leave the scratch copy behind.
		if scratch != '' {
			os.rmdir_all(scratch) or {}
		}
		println(check_report(results))
		eprintln(check_summary(results))
		if results.len > 0 && results[0].error_count > 0 {
			exit(1)
		}
	}
}

fn print_usage() {
	eprintln('Usage: py2v <input.py> [options]')
	eprintln('       py2v --package <dir> [options]')
	eprintln('')
	eprintln('Transpiles Python source code to V.')
	eprintln('')
	eprintln('Options:')
	eprintln('  -o <file>         Write output to file instead of stdout')
	eprintln('  --package <dir>   Translate a Python package as a multi-module project')
	eprintln('  --module-name <n> V module name for single-file output (default: main)')
	eprintln('  --check           Run `v -check` on the generated code and report errors')
	eprintln('  --jobs <n>        Compilers to run in parallel for --check (default: ${default_check_jobs()})')
	eprintln('  -h, --help        Show this help message')
}

// default_check_jobs is the parallelism used by `--check` when the caller does
// not pick a value. An explicit PY2V_JOBS wins.
fn default_check_jobs() int {
	raw := os.getenv('PY2V_JOBS')
	return parse_jobs(raw)
}

// parse_jobs reads a job count from `raw`, falling back to the default when the
// value is absent or not a positive integer.
fn parse_jobs(raw string) int {
	if raw == '' {
		return default_job_count
	}
	value := strconv.atoi(raw.trim_space()) or { return default_job_count }
	if value < 1 {
		return default_job_count
	}
	return value
}

const default_job_count = 8

// worst_report_limit caps how many of the worst modules `--check` prints to
// stderr. A large corpus has thousands of errors and listing every one buries
// the signal.
const worst_report_limit = 15

fn module_name_from_output_path(output_file string) string {
	dir_name := os.base(os.dir(output_file))
	if dir_name == '' || dir_name == '.' || dir_name == '/' || dir_name == '\\' {
		return 'main'
	}
	return sanitize_module_name(dir_name)
}

fn sanitize_module_name(raw string) string {
	if raw == '' {
		return 'main'
	}
	mut out := []u8{}
	for i, ch in raw {
		is_alpha := (ch >= `a` && ch <= `z`) || (ch >= `A` && ch <= `Z`)
		is_digit := ch >= `0` && ch <= `9`
		is_valid_start := is_alpha || ch == `_`
		is_valid_body := is_alpha || is_digit || ch == `_`
		if i == 0 {
			if is_valid_start {
				out << ch
			} else if is_digit {
				out << `m`
				out << `_`
				out << ch
			} else {
				out << `m`
				out << `_`
			}
			continue
		}
		if is_valid_body {
			out << ch
		} else {
			out << `_`
		}
	}
	if out.len == 0 {
		return 'main'
	}
	return out.bytestr()
}

fn format_v_code(code string) string {
	// Write to temp file, format in-place with vfmt -w, then read back
	tmp_file := os.join_path(os.vtmp_dir(), 'py2v_tmp_${os.getpid()}.v')
	os.write_file(tmp_file, code) or { return code }
	defer {
		os.rm(tmp_file) or {}
	}

	result := os.exec_opt(['v', 'fmt', '-w', tmp_file]) or { return code }
	if result.exit_code == 0 {
		formatted := os.read_file(tmp_file) or { return code }
		return formatted
	}
	// If vfmt fails, return original code
	return code
}

// run_frontend invokes the Python frontend for one source file and returns the
// parsed module.
// run_frontend parses one Python file. With `summaries` (the file `--summaries` wrote for
// the package at `root`), the frontend also knows what the package's other files export.
fn run_frontend(python_cmd string, ast_dump string, src string, summaries string, root string) !Module {
	mut cmd := [python_cmd, ast_dump, src]
	if summaries != '' {
		cmd << ['--externals', summaries, '--root', root]
	}
	res := os.exec_opt(cmd) or {
		return error('could not run frontend: ${err}')
	}
	if res.exit_code != 0 {
		return error('frontend failed for ${src}:\n${res.output}')
	}
	return parse_ast(res.output)!
}

// copy_runtime copies the runtime library (`pyrt`, found beside the frontend directory)
// into `out_root/pyrt`, without its tests. A missing runtime is an error the caller reports.
fn copy_runtime(frontend_dir string, out_root string) ! {
	source := os.join_path(os.dir(frontend_dir), 'pyrt')
	if !os.is_dir(source) {
		return error('no pyrt directory beside ${frontend_dir}')
	}
	for file in os.walk_ext(source, '.v') {
		if file.ends_with('_test.v') {
			continue
		}
		target := os.join_path(out_root, 'pyrt', file[source.len + 1..])
		os.mkdir_all(os.dir(target))!
		os.cp(file, target)!
	}
}

// collect_module_symbols returns the top-level names a module defines. These are
// the names other modules may import from it.
fn collect_module_symbols(mod Module) []string {
	mut names := mod.rebound_functions.keys()
	for stmt in mod.body {
		match stmt {
			FunctionDef {
				names << (stmt as FunctionDef).name
			}
			AsyncFunctionDef {
				names << (stmt as AsyncFunctionDef).name
			}
			ClassDef {
				names << (stmt as ClassDef).name
			}
			Assign {
				// Only simple `name = ...` binds a module-level symbol.
				targets := (stmt as Assign).targets
				if targets.len == 1 && targets[0] is Name {
					names << (targets[0] as Name).id
				}
			}
			AnnAssign {
				if (stmt as AnnAssign).target is Name {
					names << ((stmt as AnnAssign).target as Name).id
				}
			}
			else {}
		}
	}
	return names
}

// collect_module_values lists names emitted as module-level value declarations.
fn collect_module_values(mod Module) []string {
	mut names := mod.module_consts.clone()
	names << mod.rebound_functions.keys()
	for stmt in mod.body {
		if stmt is Assign && !stmt.is_typevar_assign && stmt.targets.len == 1
			&& stmt.targets[0] is Name {
			name := stmt.targets[0].id
			if name !in names { names << name }
		}
	}
	return names
}

// Reserve a V name for each function that shares its name with a sibling binding.
fn register_colliding_functions(parsed map[string]Module, dupes map[string][]string, mut registry ModuleRegistry) {
	mut keys := parsed.keys()
	keys.sort()
	for key in keys {
		info := registry.lookup(key)
		for stmt in parsed[key]!.body {
			name := match stmt {
				FunctionDef { stmt.name }
				AsyncFunctionDef { stmt.name }
				else { continue }
			}
			symbol := '${info.dotted}.${name}'
			if name == 'main' || '${info.v_module}.${name}' !in dupes
				|| symbol in registry.function_names {
				continue
			}
			serial := registry.function_names.len + 1
			kind := 'def_${to_symbol_ident(name)}_${serial}_'
			registry.function_names[symbol] = registry.helper_name(info.v_module, kind, [])
		}
	}
}

// Reserve one V type name per Python class that collides in the same V module,
// whether because sibling files define the same Python class name or because
// renamed classes (such as `lower` -> `Py2v_lower`) collide with another class.
fn register_colliding_classes(parsed map[string]Module, dupes map[string][]string, mut registry ModuleRegistry) {
	mut keys := parsed.keys()
	keys.sort()
	mut taken := map[string]bool{}
	mut emitted_counts := map[string]int{}
	mut has_verbatim := map[string]bool{}
	for key in keys {
		info := registry.lookup(key)
		for stmt in parsed[key]!.body {
			if stmt is ClassDef {
				emitted := emitted_class_name(stmt.name)
				vkey := '${info.v_module}.${emitted}'
				taken[vkey] = true
				emitted_counts[vkey]++
				if emitted == stmt.name && '${info.v_module}.${stmt.name}' !in dupes {
					has_verbatim[vkey] = true
				}
				for member in stmt.body {
					if member is FunctionDef && member.decorator_kind in [
						'staticmethod',
						'classmethod',
					] {
						registry.class_static_members['${info.dotted}.${stmt.name}.${member.name}'] = true
					}
				}
			}
		}
	}
	mut claimed := map[string]bool{}
	mut serial := 0
	for key in keys {
		info := registry.lookup(key)
		for stmt in parsed[key]!.body {
			if stmt !is ClassDef {
				continue
			}
			class_def := stmt as ClassDef
			in_dupes := '${info.v_module}.${class_def.name}' in dupes
			emitted := emitted_class_name(class_def.name)
			vkey := '${info.v_module}.${emitted}'
			if !in_dupes {
				if emitted_counts[vkey] <= 1 {
					continue
				}
				if emitted == class_def.name {
					claimed[vkey] = true
					continue
				}
				if !has_verbatim[vkey] && !claimed[vkey] {
					claimed[vkey] = true
					continue
				}
			}
			mut name := ''
			if in_dupes {
				for {
					serial++
					name = 'Py2v${emitted}${serial}'
					if '${info.v_module}.${name}' !in taken && name !in registry.module_words[info.v_module] {
						break
					}
				}
			} else {
				mut suffix := 0
				for {
					suffix++
					name = '${emitted}_${suffix}'
					if '${info.v_module}.${name}' !in taken && name !in registry.module_words[info.v_module] {
						break
					}
				}
			}
			taken['${info.v_module}.${name}'] = true
			path := '${info.dotted}.${class_def.name}'
			registry.class_names[path] = name
			for member in class_def.body {
				if member is FunctionDef && member.decorator_kind in ['staticmethod', 'classmethod'] {
					registry.class_static_members['${path}.${member.name}'] = true
				}
			}
		}
	}
}

// find_python_files recursively lists .py files under root, skipping caches.
fn find_python_files(root string) ![]string {
	mut out := []string{}
	mut queue := [root]
	for queue.len > 0 {
		dir := queue.pop()
		entries := os.ls(dir) or { continue }
		for base in entries {
			// os.ls yields basenames, so rebuild the full path.
			entry := os.join_path(dir, base)
			name := os.base(entry)
			if os.is_dir(entry) {
				// Skip caches, hidden dirs and tests for now.
				if name.starts_with('.') || name == '__pycache__' || name == 'tests' {
					continue
				}
				queue << entry
				continue
			}
			if name.ends_with('.py') {
				out << entry
			}
		}
	}
	out.sort()
	return out
}

// translate_package transpiles a Python package tree into a multi-module V
// project rooted at out_root. A file the frontend cannot translate does not
// stop the others: it is left out and returned as `path: reason`.
fn translate_package(python_cmd string, ast_dump string, package_dir string, out_root string) ![]string {
	abs_root := os.abs_path(package_dir)
	if !os.exists(abs_root) {
		return error('package directory not found: ${abs_root}')
	}
	files := find_python_files(abs_root)!

	// The root package name is the directory name, matching how Python would
	// import it if its parent were on sys.path.
	root_dotted := sanitize_module_name(os.base(abs_root))
	// When the scan root is itself a package its name prefixes everything
	// inside it; when it merely contains packages it does not.
	root_is_package := os.exists(os.join_path(abs_root, '__init__.py'))

	// What each file exports to the others (types of its functions, classes and module
	// variables), so that a call into another file has a known result. A package the
	// frontend cannot summarize is translated file by file, as before.
	mut summaries := os.join_path(os.vtmp_dir(), 'py2v_summaries_${os.getpid()}.json')
	os.exec_opt([python_cmd, ast_dump, '--summaries', abs_root, summaries]) or { summaries = '' }
	defer {
		if summaries != '' {
			os.rm(summaries) or {}
		}
	}

	// Pass 1: parse every module and record its symbols, so that cross-module
	// references can be resolved during pass 2.
	mut registry := new_module_registry()
	registry.root_dotted = root_dotted
	registry.output_root = out_root
	mut parsed := map[string]Module{}
	// Emitted output paths, so two files can never be written over each other.
	mut written := map[string]string{}
	mut skipped := []string{}
	for file in files {
		rel := rel_path(abs_root, file)
		rel_pkg := py_pkg_dotted(rel)
		pkg_dotted := qualify_pkg_dotted(rel_pkg, root_dotted, root_is_package)
		rel_stem := py_stem_from_path(rel)
		mod_dotted := join_dotted(rel_pkg, rel_stem)
		abs_mod_dotted := join_dotted(pkg_dotted, rel_stem)
		if abs_mod_dotted == '' {
			return error('cannot name module for ${rel}')
		}
		v_mod := v_module_for_pkg(pkg_dotted)
		rel_path_v := v_relpath_for(v_mod, rel)
		mod := run_frontend(python_cmd, ast_dump, file, summaries, abs_root) or {
			// The reason is one line: the exception of a Python traceback, else the first line.
			lines := err.msg().trim_space().split_into_lines()
			reason := if err.msg().contains('Traceback') { lines[lines.len - 1] } else { lines[0] }
			skipped << '${rel}: ${reason}'
			// What an earlier run wrote for this file is stale now; nothing of this run is
			// written before the second pass, so this can only remove an old file.
			stale := os.join_path(out_root, rel_path_v)
			if os.is_file(stale) {
				os.rm(stale) or { return error('cannot remove the stale ${stale}: ${err}') }
			}
			continue
		}
		parsed[abs_mod_dotted] = mod
		registry.module_words[v_mod] << mod.source_words
		if prev := written[rel_path_v] {
			return error('output collision: ${rel} and ${prev} both map to ' +
				'${rel_path_v}')
		}
		written[rel_path_v] = rel
		info := PyModuleInfo{
			dotted:        abs_mod_dotted
			v_module:      v_mod
			v_relpath:     rel_path_v
			symbols:       collect_module_symbols(mod)
			value_symbols: collect_module_values(mod)
		}
		// The source spells its own imports with the name the package has on
		// sys.path, which is not always the name the scanner would derive from
		// the directory it was pointed at. Register both spellings.
		mut aliases := []string{}
		if abs_mod_dotted != mod_dotted {
			aliases << mod_dotted
		}
		registry.add_module_under(info, aliases)
		// Class fields are looked up by the dotted path a consumer actually
		// imports under, so every spelling has to be registered, not just the
		// alternatives.
		for alias in [abs_mod_dotted, mod_dotted] {
			if alias == '' {
				continue
			}
			for cls in collect_classes(mod) {
				registry.class_fields_by_path['${alias}.${cls.name}'] = cls.fields
				registry.class_bases_by_path['${alias}.${cls.name}'] = cls.bases
			}
		}
		// Mut receivers are keyed by class and method alone: a consumer matches
		// them by the bare name it imported the class under.
		for m in collect_mut_methods(mod) {
			registry.mut_methods[m] = true
		}
	}

	// fields keep their Python names above until every module's attribute names are known
	mut attribute_names := []string{}
	for _, mod in parsed {
		attribute_names << mod.attribute_names
	}
	registry.field_names = field_spellings(attribute_names)
	for path, fields in registry.class_fields_by_path.clone() {
		registry.class_fields_by_path[path] = fields.map(registry.field_names[it] or {
			escape_leading_underscore(it)
		})
	}
	register_init_constructors(parsed, mut registry)
	register_defaulted_functions(parsed, mut registry)
	dupes := registry.collisions()
	register_colliding_functions(parsed, dupes, mut registry)
	register_colliding_classes(parsed, dupes, mut registry)
	register_wide_exports(parsed, mut registry)
	register_generator_signatures(parsed, mut registry)
	if dupes.len > 0 {
		mut keys := dupes.keys()
		keys.sort()
		for key in keys {
			owners := dupes[key]!
			eprintln('warning: symbol collision ${key} defined in ${owners.join(', ')}')
		}
	}

	// Pass 2: emit each module with the registry in place.
	mut count := 0
	mut dotted_keys := parsed.keys()
	dotted_keys.sort()
	for key in dotted_keys {
		if parsed[key]!.rebound_functions.len == 0 { continue }
		info := registry.lookup(key)
		kind := 'startup_${v_file_stem(info.v_relpath)}_'
		name := registry.helper_name(info.v_module, kind, [])
		registry.file_initializers[key] = name
		registry.module_initializers[info.v_module] << name
	}
	// A class named Sequence, Iterable or Mapping anywhere in the package keeps that
	// name from being mapped to an array or map in every module of it.
	mut abc_scan := new_transpiler()
	for key in dotted_keys {
		abc_scan.prescan_abc_names(parsed[key]!.body)
	}
	for key in dotted_keys {
		info := registry.lookup(key)
		mut t := new_transpiler()
		t.module_classes = abc_scan.module_classes.clone()
		t.emit_pub = true
		t.registry = registry
		t.current_dotted = key
		t.current_stem = v_file_stem(info.v_relpath)
		t.source_file = written[info.v_relpath]
		t.current_is_package = py_stem_from_path(os.base(key)) == ''
		t.module_name = info.v_module
		code := t.visit_module(parsed[key]!)
		formatted := format_v_code(code)
		out_path := os.join_path(out_root, info.v_relpath)
		os.mkdir_all(os.dir(out_path)) or { return err }
		os.write_file(out_path, formatted) or { return err }
		count++
	}
	// Generated code imports the runtime as `pyrt`: it goes beside the modules.
	copy_runtime(os.dir(ast_dump), out_root) or { eprintln('warning: runtime not copied: ${err}') }
	eprintln('Transpiled ${count} modules into ${out_root}')
	return skipped
}

// rel_path returns `path` expressed relative to `base`, using forward slashes.
fn rel_path(base string, path string) string {
	mut b := base.replace('\\', '/')
	mut p := path.replace('\\', '/')
	if !b.ends_with('/') {
		b += '/'
	}
	if p.starts_with(b) {
		return p[b.len..]
	}
	return os.base(p)
}

// PyClassSummary is a class name with its field order and base classes, used
// for cross-module struct literal generation.
struct PyClassSummary {
	name   string
	fields []string
	bases  []string
}

// collect_classes returns the classes a module defines together with their
// field order, so other modules can build struct literals for them.
fn collect_classes(mod Module) []PyClassSummary {
	mut out := []PyClassSummary{}
	for stmt in mod.body {
		if stmt !is ClassDef {
			continue
		}
		cd := stmt as ClassDef
		out << class_summary(cd)
		// A class nested in another is still a struct in V, so it has to be
		// registered too. Portage nests the value types it attaches to a
		// container, such as BlockerCache.BlockerData.
		for inner in cd.body {
			if inner is ClassDef {
				out << class_summary(inner)
			}
		}
	}
	return out
}

// class_summary describes one class for cross-module struct literal generation.
fn class_summary(cd ClassDef) PyClassSummary {
	mut fields := []string{}
	for field in cd.declarations.keys() {
		fields << field
	}
	mut bases := []string{}
	for base in cd.bases {
		if base is Name {
			bases << (base as Name).id
		} else if base is Attribute {
			bases << (base as Attribute).attr
		}
	}
	return PyClassSummary{
		name:   cd.name
		fields: fields
		bases:  bases
	}
}

// collect_mut_methods returns `Class.method` pairs whose V receiver is `mut`.
fn collect_mut_methods(mod Module) []string {
	mut out := []string{}
	for stmt in mod.body {
		if stmt !is ClassDef {
			continue
		}
		cd := stmt as ClassDef
		for body in cd.body {
			if body !is FunctionDef {
				continue
			}
			fd := body as FunctionDef
			is_binop := fd.dunder_op in ['+', '-', '*', '/', '%', '==', '!=', '<', '<=', '>=']
			if !is_binop && ('self' in fd.mutable_vars || fd.name == '__init__') {
				mut v_name := fd.dunder_op
				if v_name == '' {
					v_name = python_dunder_method_names[fd.name] or { fd.name }
				}
				out << '${cd.name}.${v_name}'
			}
		}
	}
	return out
}
