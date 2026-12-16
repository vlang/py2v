module main

// Location information for AST nodes
pub struct Location {
pub:
	lineno         int
	col_offset     int
	end_lineno     int
	end_col_offset int
	// text_shape tells how Python shows a value V holds as an array, by the type the file
	// declares: `plain` (lists and dicts), `bytes`, `int_tuple` or `other`.
	text_shape string
	// bool_text marks array-backed tuples and containers requiring Python's bool spelling.
	bool_text string
}

// Context types for Name nodes
pub type ExprContext = Load | Store | Del

pub struct Load {}

pub struct Store {}

pub struct Del {}

// Operator types
pub type BoolOperator = And | Or

pub struct And {}

pub struct Or {}

pub type UnaryOperator = Invert | Not | UAdd | USub

pub struct Invert {}

pub struct Not {}

pub struct UAdd {}

pub struct USub {}

pub type Operator = Add
	| BitAnd
	| BitOr
	| BitXor
	| Div
	| FloorDiv
	| LShift
	| MatMult
	| Mod
	| Mult
	| Pow
	| RShift
	| Sub

pub struct Add {}

pub struct Sub {}

pub struct Mult {}

pub struct MatMult {}

pub struct Div {}

pub struct Mod {}

pub struct Pow {}

pub struct LShift {}

pub struct RShift {}

pub struct BitOr {}

pub struct BitXor {}

pub struct BitAnd {}

pub struct FloorDiv {}

pub type CmpOp = Eq | NotEq | Lt | LtE | Gt | GtE | Is | IsNot | In | NotIn

pub struct Eq {}

pub struct NotEq {}

pub struct Lt {}

pub struct LtE {}

pub struct Gt {}

pub struct GtE {}

pub struct Is {}

pub struct IsNot {}

pub struct In {}

pub struct NotIn {}

// Forward declarations - all expression and statement types
// Constant is listed first so V's type_default_impl uses it as the default
// variant — Constant does not contain any Expr fields, breaking the recursion
// that would otherwise occur through Attribute.value Expr.
pub type Expr = Constant
	| Attribute
	| Await
	| BinOp
	| BoolOp
	| Call
	| Compare
	| Dict
	| DictComp
	| FormattedValue
	| GeneratorExp
	| IfExp
	| JoinedStr
	| Lambda
	| List
	| ListComp
	| Name
	| NamedExpr
	| Set
	| SetComp
	| Slice
	| Starred
	| Subscript
	| Tuple
	| UnaryOp
	| Yield
	| YieldFrom

// Pass is listed first so V's type_default_impl uses it as the default
// variant — Pass has no Expr/Stmt fields, preventing deep recursion through
// AnnAssign.target Expr.
pub type Stmt = Pass
	| AnnAssign
	| Assert
	| Assign
	| AsyncFor
	| AsyncFunctionDef
	| AsyncWith
	| AugAssign
	| Break
	| ClassDef
	| Continue
	| Delete
	| ExprStmt
	| For
	| FunctionDef
	| Global
	| If
	| Import
	| ImportFrom
	| Match
	| Nonlocal
	| Raise
	| Return
	| Try
	| TypeAlias
	| While
	| With

// Module is the root node
pub struct Module {
pub mut:
	// Module-level unprovable aliases require an explicit import-time boundary.
	list_identity_module_errors []string
	body                        []Stmt
	loc                         Location
	docstring_comment           ?string
	// source_words lists the words of the source as py2v may emit them; temps avoid them.
	source_words           []string
	condition_walrus_names []string
	// module_consts names the module-level values that functions read.
	module_consts []string
	// attribute_names lists every name the file may use as an attribute (field_spellings).
	attribute_names []string
	// rebound_functions maps a module function value to its first implementation.
	rebound_functions map[string]string
}

// Expressions
pub struct Constant {
pub mut:
	value        ConstantValue
	kind         ?string
	loc          Location
	v_annotation ?string
}

pub type ConstantValue = BytesValue
	| ComplexValue
	| EllipsisValue
	| NoneValue
	| bool
	| f64
	| i64
	| int
	| string
	| u64

pub struct BytesValue {
pub:
	data []u8
}

pub struct NoneValue {}

pub struct EllipsisValue {}

// ComplexValue represents a Python complex literal (real + imag*j).
pub struct ComplexValue {
pub:
	real f64
	imag f64
}

pub struct Name {
pub mut:
	id           string
	ctx          ExprContext
	loc          Location
	is_mutable   bool
	v_annotation ?string
	// math_member is set on a read of a name bound by `from math import ...`:
	// the member's name in Python's math module.
	math_member string
	// api identifies the resolved class in an annotation: a runtime API path or a
	// __project_type__ path to a class supplied by a type-only project import.
	api string
	// class_path is the defining Python module and class, if resolved.
	class_path string
}

pub struct BinOp {
pub mut:
	left         &Expr
	op           Operator
	right        &Expr
	loc          Location
	v_annotation ?string
	// list_items annotates the items of both operands where the frontend proved them lists of
	// one exactly known item type
	list_items string
}

pub struct UnaryOp {
pub mut:
	op           UnaryOperator
	operand      &Expr
	loc          Location
	v_annotation ?string
}

pub struct BoolOp {
pub mut:
	op           BoolOperator
	values       []Expr
	loc          Location
	v_annotation ?string
}

pub struct Compare {
pub mut:
	truth_test   bool
	same_object  bool // `is` between two references to objects of one class, or of a field and None
	left         &Expr
	ops          []CmpOp
	comparators  []Expr
	loc          Location
	v_annotation ?string
}

pub struct Call {
pub mut:
	func         &Expr
	args         []Expr
	keywords     []Keyword
	loc          Location
	v_annotation ?string
	// subject_class is set on an isinstance() call whose first argument is a
	// parameter of the enclosing function annotated with a builtin class a V
	// type stands for; it names that class (int, float, str, bool, list, dict).
	subject_class string
	// The isinstance type argument is a runtime binding, not a static V type name.
	isinstance_dynamic_types bool
	// Result proved from a resolved project class and its bases.
	isinstance_nominal string
	// api is the Python name of the runtime library entry this call resolved to
	// (`datetime.datetime.now`), or empty.
	api string
	// callee_returns is the return annotation of the definition an unpacked call names.
	callee_returns ?&Expr
	// propagate: the call can fail and stands in straight-line code of a function that
	// returns a result, so its error is passed on with `!`.
	propagate bool
	// guard: the number of the enclosing `try` whose handlers take this call's error.
	guard int
}

pub struct Keyword {
pub mut:
	arg   ?string
	value Expr
	loc   Location
}

pub struct Attribute {
pub mut:
	// A first-class list append planned by the frontend, or a refusal reason.
	bound_append string
	value        &Expr
	attr         string
	ctx          ExprContext
	loc          Location
	v_annotation ?string
	// api is the Python name of the runtime library entry this attribute resolved to
	// (`datetime.timezone.utc`), or empty.
	api        string
	class_path string
}

pub struct Subscript {
pub mut:
	value         &Expr
	slice         &Expr
	ctx           ExprContext
	loc           Location
	v_annotation  ?string
	is_annotation bool
	key_read      string // 'load', 'once' or 'store': a dict read that raises KeyError
	route         int    // where its KeyError goes: guard N, -1 the caller, 0 nowhere
}

pub struct Slice {
pub mut:
	lower ?&Expr
	upper ?&Expr
	step  ?&Expr
	loc   Location
}

pub struct List {
pub mut:
	elts         []Expr
	ctx          ExprContext
	loc          Location
	v_annotation ?string
	// list_items annotates the items of a display with starred lists where the frontend proved
	// every part of one exactly known item type
	list_items string
}

pub struct Tuple {
pub mut:
	elts         []Expr
	ctx          ExprContext
	loc          Location
	v_annotation ?string
}

pub struct Dict {
pub mut:
	keys         []?Expr
	values       []Expr
	loc          Location
	v_annotation ?string
}

pub struct Set {
pub mut:
	elts         []Expr
	loc          Location
	v_annotation ?string
}

pub struct IfExp {
pub mut:
	test   &Expr
	body   &Expr
	orelse &Expr
	loc    Location
}

pub struct Lambda {
pub mut:
	list_identity_error string
	args                Arguments
	body                &Expr
	loc                 Location
	v_annotation        ?string
	inlinable           bool
	body_src            ?string
}

pub struct ListComp {
pub mut:
	elt        &Expr
	generators []Comprehension
	loc        Location
}

pub struct SetComp {
pub mut:
	elt        &Expr
	generators []Comprehension
	loc        Location
}

pub struct DictComp {
pub mut:
	key        &Expr
	value      &Expr
	generators []Comprehension
	loc        Location
}

pub struct GeneratorExp {
pub mut:
	elt        &Expr
	generators []Comprehension
	loc        Location
}

pub struct Comprehension {
pub mut:
	target       &Expr
	iter         &Expr
	ifs          []Expr
	is_async     bool
	nested_scope string
}

pub struct Await {
pub mut:
	value &Expr
	loc   Location
}

pub struct Yield {
pub mut:
	value         ?&Expr
	loc           Location
	used_as_value bool
}

pub struct YieldFrom {
pub mut:
	value         &Expr
	loc           Location
	used_as_value bool
}

pub struct FormattedValue {
pub mut:
	value         &Expr
	conversion    int
	format_spec   ?&Expr
	nested_format string
	loc           Location
}

pub struct JoinedStr {
pub mut:
	values []Expr
	loc    Location
}

pub struct NamedExpr {
pub mut:
	target &Expr
	value  &Expr
	loc    Location
	// hoist marks a walrus that is the whole test of an `if` and that the
	// frontend's conservative binding check approved; a target that an
	// unannotated function or a lambda returns is excluded.
	hoist bool
}

pub struct Starred {
pub mut:
	value &Expr
	ctx   ExprContext
	loc   Location
}

// Statements
pub struct FunctionDef {
pub mut:
	is_nested       bool
	capture_names   []string
	capture_mutable []string
	capture_refusal string
	capture_types   map[string]string // JSON uses name/annotation records for arbitrary Python names.
	is_recursive    bool
	name            string
	args            Arguments
	body            []Stmt
	decorator_list  []Expr
	returns         ?&Expr
	type_comment    ?string
	loc             Location
	is_generator    bool
	is_void         bool
	// raises: the function returns a V result (`!T`); see the frontend's error plan.
	raises                 bool
	mutable_vars           []string
	is_class_method        bool
	class_name             string
	decorator_kind         string
	dunder_op              string
	v_annotation           string // Inferred return type (e.g., 'int', 'bool')
	condition_walrus_names []string
}

pub struct AsyncFunctionDef {
pub mut:
	is_nested              bool
	capture_names          []string
	capture_mutable        []string
	capture_refusal        string
	capture_types          map[string]string // JSON uses name/annotation records for arbitrary Python names.
	is_recursive           bool
	name                   string
	args                   Arguments
	body                   []Stmt
	decorator_list         []Expr
	returns                ?Expr
	type_comment           ?string
	loc                    Location
	is_generator           bool
	is_void                bool
	mutable_vars           []string
	is_class_method        bool
	class_name             string
	decorator_kind         string
	dunder_op              string
	v_annotation           string // Inferred return type (e.g., 'int', 'bool')
	condition_walrus_names []string
}

pub struct Arguments {
pub mut:
	posonlyargs []Arg
	args        []Arg
	vararg      ?Arg
	kwonlyargs  []Arg
	kw_defaults []?Expr
	kwarg       ?Arg
	defaults    []Expr
}

pub struct Arg {
pub mut:
	arg          string
	annotation   ?&Expr
	type_comment ?string
	// is_mutable records caller-side mutability independently of the local binding.
	is_mutable bool = true
	// v_annotation is an inferred type for a parameter the frontend could not
	// read from an annotation, such as one that only feeds an annotated field.
	v_annotation string
	loc          Location
}

pub struct ClassDef {
pub mut:
	name           string
	bases          []Expr
	keywords       []Keyword
	body           []Stmt
	decorator_list []Expr
	loc            Location
	declarations   map[string]string
	// The Python text shape of each field with a supported container declaration.
	field_bool_text map[string]string
	// Unannotated fields written by a non-forwarding initializer whose value
	// type could not be established before allocating the instance.
	unresolved_init_fields []string
	class_defaults         map[string]Expr
	docstring_comment      ?string
	is_protocol            bool
	type_params            []string
	// Python's text of an instance is what its `__repr__` returns: no `__str__` is
	// defined or inherited (see `_lower_class_text`).
	repr_text bool
	// The int, float, str and bool fields of a dataclass or NamedTuple, in order, when
	// they are all that Python's text of an instance shows (see `_lower_class_text`), and
	// those of them declared `float` that may hold a Python int.
	text_fields      []string
	text_open_floats []string
}

pub struct Return {
pub mut:
	value ?&Expr
	loc   Location
}

pub struct Delete {
pub mut:
	targets []Expr
	loc     Location
}

pub struct Assign {
pub mut:
	targets           []Expr
	value             &Expr
	type_comment      ?string
	loc               Location
	redefined_targets []string
	is_typevar_assign bool
	literal_values    []string // non-empty when Literal[v1, v2, ...] assignment
	literal_name      string   // name being bound (e.g. 'Status' in Status = Literal[...])
}

pub struct AugAssign {
pub mut:
	target &Expr
	op     Operator
	value  Expr
	loc    Location
}

pub struct AnnAssign {
pub mut:
	target     &Expr
	annotation &Expr
	value      ?&Expr
	simple     int
	loc        Location
}

pub struct For {
pub mut:
	target       &Expr
	iter         &Expr
	body         []Stmt
	orelse       []Stmt
	type_comment ?string
	loc          Location
	level        int
}

pub struct AsyncFor {
pub mut:
	target       &Expr
	iter         &Expr
	body         []Stmt
	orelse       []Stmt
	type_comment ?string
	loc          Location
	level        int
}

pub struct While {
pub mut:
	test   &Expr
	body   []Stmt
	orelse []Stmt
	loc    Location
	level  int
}

pub struct If {
pub mut:
	int_default            string
	test                   &Expr
	body                   []Stmt
	orelse                 []Stmt
	loc                    Location
	level                  int
	lower_condition_walrus bool
}

pub struct With {
pub mut:
	items        []WithItem
	body         []Stmt
	type_comment ?string
	loc          Location
}

pub struct WithItem {
pub mut:
	context_expr  &Expr
	optional_vars ?&Expr
}

pub struct AsyncWith {
pub mut:
	items        []WithItem
	body         []Stmt
	type_comment ?string
	loc          Location
}

pub struct Raise {
pub mut:
	exc   ?&Expr
	cause ?&Expr
	loc   Location
	// mode: how the frontend planned the raise: `result` (return the error from a function
	// that returns a result), `guard` (hand it to the handlers of try number `guard`),
	// `reraise` (pass on the error that try's handler caught); empty: not planned.
	mode  string
	guard int
	// bases: for a class of the translated file, its bases down to the builtin ones.
	bases []string
}

pub struct Try {
pub mut:
	body               []Stmt
	handlers           []ExceptHandler
	orelse             []Stmt
	finalbody          []Stmt
	loc                Location
	is_exception_group bool
	// guard: a number when the frontend planned this `try` to run its handlers (0: not).
	guard int
}

pub struct ExceptHandler {
pub mut:
	typ  ?&Expr
	name ?string
	body []Stmt
	loc  Location
	// classes: the Python class names the handler takes, as the runtime knows them.
	classes []string
}

pub struct Assert {
pub mut:
	test &Expr
	msg  ?&Expr
	loc  Location
}

pub struct Import {
pub mut:
	names []Alias
	loc   Location
}

pub struct ImportFrom {
pub mut:
	mod   ?string
	names []Alias
	level int
	loc   Location
}

pub struct Alias {
pub mut:
	name   string
	asname ?string
	loc    Location
}

pub struct Global {
pub mut:
	names []string
	loc   Location
}

pub struct Nonlocal {
pub mut:
	names []string
	loc   Location
}

pub struct ExprStmt {
pub mut:
	value &Expr
	loc   Location
}

pub struct Pass {
pub mut:
	loc                 Location
	list_identity_error string
}

pub struct Break {
pub mut:
	loc Location
}

pub struct Continue {
pub mut:
	loc Location
}

// TypeAlias represents Python 3.12+ `type X = Y` statements.
pub struct TypeAlias {
pub mut:
	name  &Expr
	value &Expr
	loc   Location
}

// Match represents a Python 3.10+ structural pattern matching statement.
pub struct Match {
pub mut:
	subject &Expr
	cases   []MatchCase
	loc     Location
}

// MatchAs represents a capture pattern (`case x:`) or wildcard (`case _:`).
pub struct MatchAs {
pub mut:
	name    ?string
	pattern ?&MatchPattern
	loc     Location
}

// MatchCase is a single arm in a match statement.
pub struct MatchCase {
pub mut:
	pattern MatchPattern
	guard   ?&Expr
	body    []Stmt
	loc     Location
}

// MatchClass represents a class pattern like `case Point(x=0, y=0):`.
pub struct MatchClass {
pub mut:
	cls          &Expr
	patterns     []MatchPattern
	kwd_attrs    []string
	kwd_patterns []MatchPattern
	loc          Location
}

// MatchMapping represents a mapping pattern like `case {'key': val}:`.
pub struct MatchMapping {
pub mut:
	keys     []Expr
	patterns []MatchPattern
	rest     ?string
	loc      Location
}

// MatchOr represents an or pattern like `case 1 | 2:`.
pub struct MatchOr {
pub mut:
	patterns []MatchPattern
	loc      Location
}

// MatchPattern is the sum type for all match pattern kinds.
pub type MatchPattern = MatchAs
	| MatchClass
	| MatchMapping
	| MatchOr
	| MatchSequence
	| MatchSingleton
	| MatchStar
	| MatchValue

// MatchSequence represents a sequence pattern like `case [x, y]:`.
pub struct MatchSequence {
pub mut:
	patterns []MatchPattern
	loc      Location
}

// MatchSingleton represents a None / True / False pattern.
// value is "none", "true", or "false".
pub struct MatchSingleton {
pub mut:
	value string
	loc   Location
}

// MatchStar represents a starred element in a sequence pattern like `[first, *rest]`.
pub struct MatchStar {
pub mut:
	name ?string
	loc  Location
}

// MatchValue represents a constant-value pattern like `case 42:` or `case Color.RED:`.
pub struct MatchValue {
pub mut:
	value Expr
	loc   Location
}

// make_loc creates a Location with the given line/column offsets.
pub fn make_loc(lineno int, col_offset int, end_lineno int, end_col_offset int) Location {
	return Location{
		lineno:         lineno
		col_offset:     col_offset
		end_lineno:     end_lineno
		end_col_offset: end_col_offset
	}
}
