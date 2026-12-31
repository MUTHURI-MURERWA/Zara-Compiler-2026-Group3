"""
ZARA PROGRAMMING LANGUAGE
WEEK 9 - OBJECT-ORIENTED SEMANTIC ANALYSIS

Responsibilities:
1. Collect class declarations (fields, methods, parent)
2. Validate inheritance (parent exists, no cycles, no self-inheritance)
3. Resolve inherited fields and methods
4. Validate method overrides
5. Validate object creation (new ClassName(...))
6. Validate method calls on objects (obj.method(...))
7. Validate field access (obj.field)
8. Enforce inheritance compatibility (derived -> base assignment)
9. Validate class-typed variable declarations and assignments

AST conventions follow src/parser/ast_reference.md (dict nodes with "type").

AST nodes consumed by this analyzer:
    ClassDeclaration    { name, parent, members }
    FieldDeclaration    { name, data_type }
    MethodDeclaration   { name, return_type, parameters, body }
    NewExpression       { class_name, arguments }
    CallExpression      { callee: MemberAccess, arguments }
    MemberAccess        { object, member }
    Identifier          { name }
    Literal             { data_type, value }
    VariableDeclaration { data_type, name, initializer }
    Assignment          { target, value }

Note: The lexer/parser do not yet emit ClassDeclaration / FieldDeclaration /
MethodDeclaration / NewExpression. This module is analysis-only (Option C) and
is ready to plug into the pipeline once those nodes are produced.
"""

from dataclasses import dataclass, field
from typing import Dict, List, Optional, Set


# =========================
# ERRORS
# =========================

class OOPError(Exception):
    """Base exception for object-oriented semantic errors."""


class OOPTypeError(OOPError):
    """Raised when an expression or assignment has an invalid OOP type."""


class OOPInheritanceError(OOPError):
    """Raised when an inheritance relationship is invalid."""


class OOPMemberError(OOPError):
    """Raised when a class member is used incorrectly."""


# =========================
# DATA STRUCTURES
# =========================

@dataclass
class ParameterInfo:
    name: str
    data_type: str


@dataclass
class MethodInfo:
    name: str
    return_type: str
    parameters: List[ParameterInfo]
    owner_class: str
    is_override: bool = False


@dataclass
class FieldInfo:
    name: str
    data_type: str
    owner_class: str
    is_inherited: bool = False


@dataclass
class ClassInfo:
    name: str
    parent: Optional[str] = None
    fields: Dict[str, FieldInfo] = field(default_factory=dict)
    methods: Dict[str, MethodInfo] = field(default_factory=dict)


# =========================
# OOP ANALYZER
# =========================

class OOPAnalyzer:

    VALID_TYPES = {
        "Integer", "Float", "String", "Array", "Stack", "Boolean", "Null"
    }

    def __init__(self, symbol_table=None):
        self.symbol_table = symbol_table
        self.errors: List[str] = []
        self.classes: Dict[str, ClassInfo] = {}
        self.variable_types: Dict[str, str] = {}
        self.current_class: Optional[str] = None
        self._current_method_returns: Optional[str] = None

    # --------------------------------------------------
    # PUBLIC ENTRY POINT
    # --------------------------------------------------

    def analyze(self, ast) -> List[str]:
        """Analyze a Program AST for object-oriented correctness."""
        self.errors.clear()
        self.classes.clear()
        self.variable_types.clear()
        self.current_class = None
        self._current_method_returns = None

        if ast is None:
            raise OOPError("Cannot analyze an empty AST.")

        if not isinstance(ast, dict) or ast.get("type") != "Program":
            raise OOPError("Expected a Program AST node.")

        # Pass 1: collect class declarations
        self._collect_classes(ast)

        # Pass 2: validate inheritance
        self._validate_inheritance()

        # Pass 3: resolve inherited members
        self._resolve_inherited_members()

        # Pass 4: validate class bodies (overrides, method bodies)
        self._validate_class_bodies(ast)

        # Pass 5: validate top-level statements
        self._analyze_statements(ast.get("statements", []))

        return self.errors

    def error(self, message: str):
        self.errors.append(message)

    # --------------------------------------------------
    # PASS 1: CLASS COLLECTION
    # --------------------------------------------------

    def _collect_classes(self, ast):
        for node in self._walk(ast):
            if self._node_type(node) != "ClassDeclaration":
                continue

            name = self._attr(node, "name")
            parent = self._attr(node, "parent")

            if not name:
                self.error("Class declaration is missing a name.")
                continue

            if name in self.classes:
                self.error(f"Duplicate class declaration: '{name}'.")
                continue

            info = ClassInfo(name=name, parent=parent)

            for member in self._attr(node, "members", []) or []:
                mtype = self._node_type(member)

                if mtype == "FieldDeclaration":
                    fname = self._attr(member, "name")
                    ftype = self._attr(member, "data_type")

                    if not fname or not ftype:
                        self.error(
                            f"Field in class '{name}' is missing a name or type."
                        )
                        continue

                    if not self._is_valid_type(ftype):
                        self.error(
                            f"Field '{fname}' in class '{name}' has "
                            f"unsupported type '{ftype}'."
                        )
                        continue

                    if fname in info.fields:
                        self.error(
                            f"Duplicate field '{fname}' in class '{name}'."
                        )
                        continue

                    info.fields[fname] = FieldInfo(
                        name=fname,
                        data_type=ftype,
                        owner_class=name,
                    )

                elif mtype == "MethodDeclaration":
                    mname = self._attr(member, "name")
                    ret = self._attr(member, "return_type", "Null")
                    params = self._attr(member, "parameters", []) or []

                    if not mname:
                        self.error(
                            f"Method in class '{name}' is missing a name."
                        )
                        continue

                    if not self._is_valid_type(ret):
                        self.error(
                            f"Method '{mname}' in class '{name}' has "
                            f"unsupported return type '{ret}'."
                        )
                        continue

                    param_infos = []
                    seen_params = set()

                    for param in params:
                        pname = self._attr(param, "name")
                        ptype = self._attr(param, "data_type")

                        if not pname or not self._is_valid_type(ptype):
                            self.error(
                                f"Invalid parameter in method "
                                f"'{mname}' of class '{name}'."
                            )
                            continue

                        if pname in seen_params:
                            self.error(
                                f"Duplicate parameter '{pname}' in method "
                                f"'{mname}' of class '{name}'."
                            )
                            continue

                        seen_params.add(pname)
                        param_infos.append(ParameterInfo(pname, ptype))

                    if mname in info.methods:
                        self.error(
                            f"Duplicate method '{mname}' in class '{name}'."
                        )
                        continue

                    info.methods[mname] = MethodInfo(
                        name=mname,
                        return_type=ret,
                        parameters=param_infos,
                        owner_class=name,
                    )

                else:
                    self.error(
                        f"Unsupported class member '{mtype}' "
                        f"in class '{name}'."
                    )

            self.classes[name] = info

    # --------------------------------------------------
    # PASS 2: INHERITANCE VALIDATION
    # --------------------------------------------------

    def _validate_inheritance(self):
        for cname, cinfo in self.classes.items():
            if cinfo.parent is None:
                continue

            if cinfo.parent == cname:
                self.error(f"Class '{cname}' cannot extend itself.")
                continue

            if cinfo.parent not in self.classes:
                self.error(
                    f"Class '{cname}' extends unknown class '{cinfo.parent}'."
                )
                continue

            visited: Set[str] = {cname}
            current = cinfo.parent

            while current is not None:
                if current in visited:
                    self.error(
                        f"Circular inheritance detected involving '{cname}'."
                    )
                    break

                visited.add(current)
                parent_info = self.classes.get(current)
                current = parent_info.parent if parent_info else None

    # --------------------------------------------------
    # PASS 3: INHERITED MEMBER RESOLUTION
    # --------------------------------------------------

    def _resolve_inherited_members(self):
        for cname, cinfo in self.classes.items():
            if cinfo.parent is None:
                continue

            parent = self.classes.get(cinfo.parent)

            if parent is None:
                continue

            for fname, finfo in parent.fields.items():
                if fname not in cinfo.fields:
                    cinfo.fields[fname] = FieldInfo(
                        name=finfo.name,
                        data_type=finfo.data_type,
                        owner_class=finfo.owner_class,
                        is_inherited=True,
                    )

            for mname, minfo in parent.methods.items():
                if mname not in cinfo.methods:
                    cinfo.methods[mname] = MethodInfo(
                        name=minfo.name,
                        return_type=minfo.return_type,
                        parameters=list(minfo.parameters),
                        owner_class=minfo.owner_class,
                    )

    # --------------------------------------------------
    # PASS 4: CLASS BODY VALIDATION
    # --------------------------------------------------

    def _validate_class_bodies(self, ast):
        for node in self._walk(ast):
            if self._node_type(node) != "ClassDeclaration":
                continue

            cname = self._attr(node, "name")
            cinfo = self.classes.get(cname)

            if cinfo is None:
                continue

            self.current_class = cname

            try:
                for member in self._attr(node, "members", []) or []:
                    if self._node_type(member) != "MethodDeclaration":
                        continue

                    mname = self._attr(member, "name")
                    minfo = cinfo.methods.get(mname)

                    if minfo is None:
                        continue

                    # Override validation
                    parent_method = self._find_method_in_ancestors(
                        cinfo.parent, mname
                    )

                    if parent_method is not None:
                        minfo.is_override = True
                        self._validate_override(cname, minfo, parent_method)

                    # Method body validation
                    body = self._attr(member, "body")
                    self._current_method_returns = minfo.return_type

                    # Register parameters as variables for body analysis
                    saved_vars = dict(self.variable_types)

                    for param in minfo.parameters:
                        self.variable_types[param.name] = param.data_type

                    self._analyze_statement(body)
                    self.variable_types = saved_vars
                    self._current_method_returns = None
            finally:
                self.current_class = None

    def _validate_override(self, class_name, child, parent):
        if parent.return_type != child.return_type:
            self.error(
                f"Method '{child.name}' in class '{class_name}' overrides "
                f"a parent method with a different return type "
                f"({child.return_type} vs {parent.return_type})."
            )

        if len(parent.parameters) != len(child.parameters):
            self.error(
                f"Method '{child.name}' in class '{class_name}' overrides "
                f"a parent method with a different parameter count."
            )
            return

        for child_p, parent_p in zip(child.parameters, parent.parameters):
            if child_p.data_type != parent_p.data_type:
                self.error(
                    f"Method '{child.name}' in class '{class_name}' "
                    f"overrides a parent method with a different parameter "
                    f"type ({child_p.data_type} vs {parent_p.data_type})."
                )

    def _find_method_in_ancestors(self, class_name, method_name):
        current = class_name
        visited = set()

        while current is not None and current not in visited:
            visited.add(current)
            cinfo = self.classes.get(current)

            if cinfo is None:
                return None

            method = cinfo.methods.get(method_name)

            if method is not None and method.owner_class == current:
                return method

            current = cinfo.parent

        return None

    # --------------------------------------------------
    # PASS 5: STATEMENT / EXPRESSION ANALYSIS
    # --------------------------------------------------

    def _analyze_statements(self, statements):
        for statement in statements or []:
            self._analyze_statement(statement)

    def _analyze_statement(self, statement):
        if not isinstance(statement, dict):
            return

        stype = self._node_type(statement)

        if stype == "VariableDeclaration":
            self._analyze_variable_declaration(statement)

        elif stype == "Assignment":
            self._analyze_assignment(statement)

        elif stype == "ExpressionStatement":
            self._analyze_expression(statement.get("expression"))

        elif stype == "PrintStatement":
            for arg in statement.get("arguments", []) or []:
                self._analyze_expression(arg)

        elif stype == "Block":
            self._analyze_statements(statement.get("statements", []))

        elif stype == "IfStatement":
            self._analyze_expression(statement.get("condition"))
            self._analyze_statement(statement.get("then_branch"))

            if statement.get("else_branch") is not None:
                self._analyze_statement(statement.get("else_branch"))

        elif stype == "ForStatement":
            if statement.get("initializer") is not None:
                self._analyze_statement(statement["initializer"])

            self._analyze_expression(statement.get("condition"))

            if statement.get("update") is not None:
                self._analyze_statement(statement["update"])

            self._analyze_statement(statement.get("body"))

        elif stype == "DoWhileStatement":
            self._analyze_statement(statement.get("body"))
            self._analyze_expression(statement.get("condition"))

        elif stype == "FunctionDeclaration":
            # Register function parameters so they are visible inside the body.
            saved_vars = dict(self.variable_types)

            for param in statement.get("parameters", []) or []:
                pname = self._attr(param, "name")
                ptype = self._attr(param, "data_type")
                if pname and ptype:
                    self.variable_types[pname] = ptype

            self._analyze_statement(statement.get("body"))
            self.variable_types = saved_vars

        elif stype == "ReturnStatement":
            self._analyze_expression(statement.get("value"))

    def _analyze_variable_declaration(self, statement):
        name = statement.get("name")
        data_type = statement.get("data_type")
        initializer = statement.get("initializer")

        if name and data_type:
            self.variable_types[name] = data_type

        if initializer is None:
            return

        init_type = self._analyze_expression(initializer)

        if init_type is None:
            return

        if data_type in self.classes:
            if init_type == "Null":
                return

            if init_type not in self.classes:
                self.error(
                    f"Cannot initialize '{data_type}' variable '{name}' with "
                    f"non-class expression of type '{init_type}'."
                )
                return

            if not self._is_subclass(init_type, data_type):
                self.error(
                    f"Cannot assign '{init_type}' object to "
                    f"'{data_type}' variable '{name}'."
                )

    def _analyze_assignment(self, statement):
        target = statement.get("target")
        value = statement.get("value")

        if not isinstance(target, dict):
            return

        ttype = self._node_type(target)

        if ttype == "Identifier":
            name = target.get("name")
            symbol_type = self._lookup_variable_type(name)

            if symbol_type is None or symbol_type not in self.classes:
                return

            value_type = self._analyze_expression(value)

            if value_type is None or value_type == "Null":
                return

            if value_type not in self.classes:
                self.error(
                    f"Cannot assign '{value_type}' to '{symbol_type}' variable "
                    f"'{name}'."
                )
                return

            if not self._is_subclass(value_type, symbol_type):
                self.error(
                    f"Cannot assign '{value_type}' object to "
                    f"'{symbol_type}' variable '{name}'."
                )

        elif ttype == "MemberAccess":
            field_type = self._resolve_member_type(target)

            if field_type is None:
                return

            value_type = self._analyze_expression(value)

            if value_type is None or value_type == "Null":
                return

            if field_type in self.classes and value_type in self.classes:
                if not self._is_subclass(value_type, field_type):
                    self.error(
                        f"Cannot assign '{value_type}' to field of type "
                        f"'{field_type}'."
                    )
            elif field_type != value_type:
                self.error(
                    f"Cannot assign '{value_type}' to field of type "
                    f"'{field_type}'."
                )

        elif ttype == "IndexExpression":
            self._analyze_expression(target)

    def _analyze_expression(self, expression):
        if not isinstance(expression, dict):
            return None

        etype = self._node_type(expression)

        if etype == "Literal":
            return self._literal_type(expression)

        if etype == "Identifier":
            name = expression.get("name")
            vtype = self._lookup_variable_type(name)

            if vtype is None:
                self.error(f"Undeclared variable '{name}'.")
                return None

            return vtype

        if etype == "NewExpression":
            return self._analyze_new_expression(expression)

        if etype == "CallExpression":
            return self._analyze_call_expression(expression)

        if etype == "MemberAccess":
            return self._resolve_member_type(expression)

        if etype == "BinaryExpression":
            self._analyze_expression(expression.get("left"))
            self._analyze_expression(expression.get("right"))
            return "Boolean"

        if etype == "UnaryExpression":
            self._analyze_expression(expression.get("operand"))
            return "Boolean"

        if etype == "ArrayLiteral":
            for element in expression.get("elements", []) or []:
                self._analyze_expression(element)
            return "Array"

        if etype == "IndexExpression":
            self._analyze_expression(expression.get("array"))
            self._analyze_expression(expression.get("index"))
            return "Unknown"

        return None

    def _analyze_new_expression(self, expression):
        class_name = expression.get("class_name") or expression.get("name")
        arguments = expression.get("arguments", []) or []

        if not class_name:
            self.error("Object creation is missing a class name.")
            return None

        if class_name not in self.classes:
            self.error(
                f"Cannot create object of undeclared class '{class_name}'."
            )
            return None

        cinfo = self.classes[class_name]
        constructor = cinfo.methods.get("init") or cinfo.methods.get(class_name)

        if constructor is None:
            if arguments:
                self.error(
                    f"Class '{class_name}' has no constructor but received "
                    f"{len(arguments)} argument(s)."
                )
            for arg in arguments:
                self._analyze_expression(arg)
            return class_name

        if len(arguments) != len(constructor.parameters):
            self.error(
                f"Constructor for '{class_name}' expects "
                f"{len(constructor.parameters)} argument(s), "
                f"got {len(arguments)}."
            )

        for index, arg in enumerate(arguments):
            arg_type = self._analyze_expression(arg)

            if arg_type is None:
                continue

            if index < len(constructor.parameters):
                param = constructor.parameters[index]

                if not self._is_type_compatible(param.data_type, arg_type):
                    self.error(
                        f"Constructor argument for parameter '{param.name}' "
                        f"of class '{class_name}' expects '{param.data_type}', "
                        f"got '{arg_type}'."
                    )

        return class_name

    def _analyze_call_expression(self, expression):
        callee = expression.get("callee")
        arguments = expression.get("arguments", []) or []

        if not isinstance(callee, dict):
            return None

        if self._node_type(callee) == "MemberAccess":
            return self._analyze_method_call(callee, arguments)

        return None

    def _analyze_method_call(self, callee, arguments):
        object_node = callee.get("object")
        method_name = callee.get("member")

        object_type = self._analyze_expression(object_node)

        if object_type is None:
            return None

        if object_type not in self.classes:
            self.error(
                f"Cannot call method '{method_name}' on non-object type "
                f"'{object_type}'."
            )
            return None

        cinfo = self.classes[object_type]
        method = cinfo.methods.get(method_name)

        if method is None:
            self.error(
                f"Method '{method_name}' is not defined on class "
                f"'{object_type}'."
            )
            return None

        if len(arguments) != len(method.parameters):
            self.error(
                f"Method '{method_name}' on class '{object_type}' expects "
                f"{len(method.parameters)} argument(s), got {len(arguments)}."
            )

        for index, arg in enumerate(arguments):
            arg_type = self._analyze_expression(arg)

            if arg_type is None:
                continue

            if index < len(method.parameters):
                param = method.parameters[index]

                if not self._is_type_compatible(param.data_type, arg_type):
                    self.error(
                        f"Argument for parameter '{param.name}' of method "
                        f"'{method_name}' expects '{param.data_type}', "
                        f"got '{arg_type}'."
                    )

        return method.return_type

    def _resolve_member_type(self, member_access):
        object_node = member_access.get("object")
        member_name = member_access.get("member")

        object_type = self._analyze_expression(object_node)

        if object_type is None:
            return None

        if object_type not in self.classes:
            self.error(
                f"Cannot access member '{member_name}' on non-object type "
                f"'{object_type}'."
            )
            return None

        cinfo = self.classes[object_type]
        field = cinfo.fields.get(member_name)

        if field is None:
            self.error(
                f"Field '{member_name}' is not defined on class "
                f"'{object_type}'."
            )
            return None

        return field.data_type

    # --------------------------------------------------
    # HELPERS
    # --------------------------------------------------

    def _lookup_variable_type(self, name):
        """Check analyzer-tracked variable types first, then symbol table."""
        if not name:
            return None

        if name in self.variable_types:
            return self.variable_types[name]

        if self.symbol_table is not None:
            try:
                symbol = self.symbol_table.search(name)
                return getattr(symbol, "data_type", None)
            except Exception:
                return None

        return None

    def _literal_type(self, expression):
        token_type = expression.get("data_type")

        return {
            "INTEGER_LITERAL": "Integer",
            "FLOAT_LITERAL": "Float",
            "STRING_LITERAL": "String",
            "BOOLEAN_LITERAL": "Boolean",
            "NULL_LITERAL": "Null",
        }.get(token_type)

    def _is_valid_type(self, type_name):
        return type_name in self.VALID_TYPES or type_name in self.classes

    def _is_subclass(self, child, parent):
        if child == parent:
            return True

        visited = set()
        current = child

        while current is not None and current not in visited:
            visited.add(current)
            cinfo = self.classes.get(current)

            if cinfo is None:
                return False

            if cinfo.parent == parent:
                return True

            current = cinfo.parent

        return False

    def _is_type_compatible(self, expected, actual):
        if expected == actual:
            return True

        if expected == "Float" and actual == "Integer":
            return True

        if expected in self.classes and actual in self.classes:
            return self._is_subclass(actual, expected)

        return False

    # --------------------------------------------------
    # AST WALK HELPERS
    # --------------------------------------------------

    def _walk(self, node):
        yield node

        for child in self._children(node):
            yield from self._walk(child)

    def _children(self, node):
        if isinstance(node, dict):
            for value in node.values():
                yield from self._flatten(value)
        elif isinstance(node, (list, tuple)):
            yield from self._flatten(node)

    def _flatten(self, value):
        if isinstance(value, dict):
            yield value
        elif isinstance(value, (list, tuple)):
            for item in value:
                yield from self._flatten(item)

    def _node_type(self, node):
        if isinstance(node, dict):
            return node.get("type")
        return getattr(node, "type", None)

    def _attr(self, node, name, default=None):
        if isinstance(node, dict):
            return node.get(name, default)
        return getattr(node, name, default)
