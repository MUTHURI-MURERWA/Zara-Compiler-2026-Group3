"""
ZARA PROGRAMMING LANGUAGE
WEEK 10 - MACHINE CODE GENERATION

Translates Three-Address Code (TAC) into abstract x86-64-style assembly.

Pipeline position:
    Lexer -> Parser -> Semantic -> Translator (TAC) -> Optimizer -> [THIS] -> assembly

Instruction conventions:
    - Memory operands are referenced by name (e.g., "x", "t1").
    - "rax" is the primary accumulator register.
    - "rbx" and "rcx" are scratch registers.
    - Labels ("L1") are emitted verbatim.
    - Functions are emitted as labels followed by a body and "ret".
    - Built-ins ("print", "input") are emitted as calls to runtime helpers.

Object-oriented instructions:
    The generator includes handlers for NEW and CALL_METHOD so the compiler
    is ready for object-oriented target code once the parser and translator
    begin emitting those TAC operations (deferred from Week 9 Option C).
"""


class MachineCodeGenerationError(Exception):
    """Raised when a TAC instruction cannot be translated."""


class MachineCodeGenerator:

    # TAC binary arithmetic -> x86 mnemonic
    ARITHMETIC = {
        "ADD": "add",
        "SUB": "sub",
        "MUL": "imul",
        "DIV": "idiv",
        "MOD": "idiv",
    }

    # TAC relational -> (cmp is shared, then setcc)
    RELATIONAL = {
        "GT": "setg",
        "LT": "setl",
        "GTE": "setge",
        "LTE": "setle",
        "EQ": "sete",
        "NEQ": "setne",
    }

    # TAC logical -> x86 mnemonic
    LOGICAL = {
        "AND": "and",
        "OR": "or",
    }

    def __init__(self):
        self.lines = []
        self.variables = set()
        self.labels = set()
        self.functions = set()

    # --------------------------------------------------
    # PUBLIC ENTRY POINT
    # --------------------------------------------------

    def generate(self, tac_instructions):
        """Translate a list of TAC dicts into assembly text."""
        self.lines = []
        self.variables = set()
        self.labels = set()
        self.functions = set()

        # Pre-scan to collect variable names, labels, and function names
        self._prescan(tac_instructions)

        # Emit a data section for variables
        self._emit_data_section()

        # Emit the text section with instructions
        self.lines.append(".text")
        self.lines.append(".global main")
        self.lines.append("")

        for instruction in tac_instructions:
            self.emit_instruction(instruction)

        return "\n".join(self.lines)

    # --------------------------------------------------
    # PRE-SCAN
    # --------------------------------------------------

    def _prescan(self, instructions):
        for instr in instructions:
            op = instr.get("op")

            if op == "FUNCTION":
                name = instr.get("arg1")
                if name:
                    self.functions.add(name)

            elif op == "LABEL":
                label = instr.get("result")
                if label:
                    self.labels.add(label)

            elif op == "ASSIGN":
                self._add_operand_variable(instr.get("result"))
                self._add_operand_variable(instr.get("arg1"))

            elif op in self.ARITHMETIC or op in self.RELATIONAL or op in self.LOGICAL:
                self._add_operand_variable(instr.get("result"))
                self._add_operand_variable(instr.get("arg1"))
                self._add_operand_variable(instr.get("arg2"))

            elif op in ("NEG", "NOT"):
                self._add_operand_variable(instr.get("result"))
                self._add_operand_variable(instr.get("arg1"))

            elif op == "PRINT":
                self._add_operand_variable(instr.get("arg1"))

            elif op == "INPUT":
                self._add_operand_variable(instr.get("result"))

            elif op == "RETURN":
                self._add_operand_variable(instr.get("arg1"))

            elif op == "CALL":
                self._add_operand_variable(instr.get("result"))

            elif op == "NEW":
                self._add_operand_variable(instr.get("result"))

            elif op == "CALL_METHOD":
                self._add_operand_variable(instr.get("result"))

    def _add_operand_variable(self, value):
        """Record a name as a variable if it looks like an identifier."""
        if not isinstance(value, str):
            return

        if self._is_numeric(value):
            return

        if value in ("true", "false", "null"):
            return

        if value.startswith('"'):
            return

        self.variables.add(value)

    # --------------------------------------------------
    # DATA SECTION
    # --------------------------------------------------

    def _emit_data_section(self):
        self.lines.append(".data")
        self.lines.append("")

        for variable in sorted(self.variables):
            self.lines.append(f"{variable}:")
            self.lines.append("    .quad 0")

        self.lines.append("")

    # --------------------------------------------------
    # INSTRUCTION DISPATCH
    # --------------------------------------------------

    def emit_instruction(self, instr):
        if not isinstance(instr, dict) or "op" not in instr:
            raise MachineCodeGenerationError(
                f"Invalid TAC instruction: {instr}"
            )

        op = instr["op"]

        if op == "ASSIGN":
            self._emit_assign(instr)

        elif op in self.ARITHMETIC:
            self._emit_arithmetic(instr)

        elif op in self.RELATIONAL:
            self._emit_relational(instr)

        elif op in self.LOGICAL:
            self._emit_logical(instr)

        elif op == "NEG":
            self._emit_neg(instr)

        elif op == "NOT":
            self._emit_not(instr)

        elif op == "LABEL":
            self._emit_label(instr)

        elif op == "GOTO":
            self._emit_goto(instr)

        elif op == "IF_FALSE":
            self._emit_if_false(instr)

        elif op == "PRINT":
            self._emit_print(instr)

        elif op == "INPUT":
            self._emit_input(instr)

        elif op == "FUNCTION":
            self._emit_function(instr)

        elif op == "END_FUNCTION":
            self._emit_end_function(instr)

        elif op == "PARAM":
            self._emit_param(instr)

        elif op == "ARG":
            self._emit_arg(instr)

        elif op == "CALL":
            self._emit_call(instr)

        elif op == "RETURN":
            self._emit_return(instr)

        elif op == "NEW":
            self._emit_new(instr)

        elif op == "CALL_METHOD":
            self._emit_call_method(instr)

        elif op in (
            "ARRAY_CREATE", "ARRAY_LOAD", "ARRAY_STORE",
            "STACK_CREATE", "STACK_PUSH", "STACK_POP", "STACK_PEEK",
            "MEMBER_LOAD", "MEMBER_STORE",
        ):
            # Collections and member access are deferred to future work.
            self._emit_placeholder(instr)

        else:
            raise MachineCodeGenerationError(
                f"Unsupported TAC operation: {op}"
            )

    # --------------------------------------------------
    # ASSIGNMENT
    # --------------------------------------------------

    def _emit_assign(self, instr):
        source = self._operand(instr.get("arg1"))
        target = self._operand(instr.get("result"))

        self.lines.append(f"    mov {target}, {source}")

    # --------------------------------------------------
    # ARITHMETIC
    # --------------------------------------------------

    def _emit_arithmetic(self, instr):
        op = instr["op"]
        left = self._operand(instr.get("arg1"))
        right = self._operand(instr.get("arg2"))
        result = self._operand(instr.get("result"))

        if op in ("DIV", "MOD"):
            self.lines.append(f"    mov rax, {left}")
            self.lines.append("    cqo")
            self.lines.append(f"    idiv {right}")

            if op == "MOD":
                self.lines.append(f"    mov {result}, rdx")
            else:
                self.lines.append(f"    mov {result}, rax")
        else:
            self.lines.append(f"    mov rax, {left}")
            self.lines.append(f"    {self.ARITHMETIC[op]} rax, {right}")
            self.lines.append(f"    mov {result}, rax")

    # --------------------------------------------------
    # RELATIONAL
    # --------------------------------------------------

    def _emit_relational(self, instr):
        op = instr["op"]
        left = self._operand(instr.get("arg1"))
        right = self._operand(instr.get("arg2"))
        result = self._operand(instr.get("result"))

        self.lines.append(f"    mov rax, {left}")
        self.lines.append(f"    cmp rax, {right}")
        self.lines.append(f"    {self.RELATIONAL[op]} al")
        self.lines.append("    movzx rax, al")
        self.lines.append(f"    mov {result}, rax")

    # --------------------------------------------------
    # LOGICAL
    # --------------------------------------------------

    def _emit_logical(self, instr):
        op = instr["op"]
        left = self._operand(instr.get("arg1"))
        right = self._operand(instr.get("arg2"))
        result = self._operand(instr.get("result"))

        self.lines.append(f"    mov rax, {left}")
        self.lines.append(f"    {self.LOGICAL[op]} rax, {right}")
        self.lines.append(f"    mov {result}, rax")

    # --------------------------------------------------
    # UNARY
    # --------------------------------------------------

    def _emit_neg(self, instr):
        source = self._operand(instr.get("arg1"))
        result = self._operand(instr.get("result"))

        self.lines.append(f"    mov rax, {source}")
        self.lines.append("    neg rax")
        self.lines.append(f"    mov {result}, rax")

    def _emit_not(self, instr):
        source = self._operand(instr.get("arg1"))
        result = self._operand(instr.get("result"))

        self.lines.append(f"    mov rax, {source}")
        self.lines.append("    not rax")
        self.lines.append("    and rax, 1")
        self.lines.append(f"    mov {result}, rax")

    # --------------------------------------------------
    # CONTROL FLOW
    # --------------------------------------------------

    def _emit_label(self, instr):
        label = instr.get("result")
        self.lines.append(f"{label}:")

    def _emit_goto(self, instr):
        label = instr.get("result")
        self.lines.append(f"    jmp {label}")

    def _emit_if_false(self, instr):
        condition = self._operand(instr.get("arg1"))
        label = instr.get("result")

        self.lines.append(f"    cmp {condition}, 0")
        self.lines.append(f"    je {label}")

    # --------------------------------------------------
    # I/O
    # --------------------------------------------------

    def _emit_print(self, instr):
        value = self._operand(instr.get("arg1"))
        self.lines.append(f"    mov rdi, {value}")
        self.lines.append("    call print_int")

    def _emit_input(self, instr):
        result = self._operand(instr.get("result"))
        self.lines.append("    call input_int")
        self.lines.append(f"    mov {result}, rax")

    # --------------------------------------------------
    # FUNCTIONS
    # --------------------------------------------------

    def _emit_function(self, instr):
        name = instr.get("arg1")
        self.lines.append("")
        self.lines.append(f"{name}:")
        self.lines.append("    push rbp")
        self.lines.append("    mov rbp, rsp")

    def _emit_end_function(self, instr):
        self.lines.append("    pop rbp")
        self.lines.append("    ret")

    def _emit_param(self, instr):
        name = instr.get("arg1")
        self.lines.append(f"    mov {name}, rdi")

    def _emit_arg(self, instr):
        value = self._operand(instr.get("arg1"))
        self.lines.append(f"    mov rdi, {value}")

    def _emit_call(self, instr):
        name = instr.get("arg1")
        result = self._operand(instr.get("result"))

        self.lines.append(f"    call {name}")
        self.lines.append(f"    mov {result}, rax")

    def _emit_return(self, instr):
        value = instr.get("arg1")

        if value is not None:
            self.lines.append(f"    mov rax, {self._operand(value)}")

        self.lines.append("    pop rbp")
        self.lines.append("    ret")

    # --------------------------------------------------
    # OBJECT-ORIENTED (ready for future translator support)
    # --------------------------------------------------

    def _emit_new(self, instr):
        """
        Allocate an object and run its constructor.

        TAC form (planned):
            {"op": "NEW", "arg1": "ClassName", "arg2": size, "result": "t1"}
        """
        class_name = instr.get("arg1")
        size = instr.get("arg2") or 0
        result = self._operand(instr.get("result"))

        self.lines.append(f"    mov rdi, {size}")
        self.lines.append("    call malloc")
        self.lines.append(f"    mov {result}, rax")
        self.lines.append(f"    mov rdi, {result}")
        self.lines.append(f"    call {class_name}_init")
        self.lines.append(f"    mov {result}, rax")

    def _emit_call_method(self, instr):
        """
        Dispatch a method call through the object's dispatch vector.

        TAC form (planned):
            {"op": "CALL_METHOD", "arg1": "obj", "arg2": "method",
             "result": "t1"}
        """
        obj = self._operand(instr.get("arg1"))
        method = instr.get("arg2")
        result = self._operand(instr.get("result"))

        self.lines.append(f"    mov rdi, {obj}")
        self.lines.append(f"    call {obj}_{method}")

        if result:
            self.lines.append(f"    mov {result}, rax")

    # --------------------------------------------------
    # PLACEHOLDERS
    # --------------------------------------------------

    def _emit_placeholder(self, instr):
        self.lines.append(
            f"    # TODO: {instr['op']} "
            f"{instr.get('arg1')}, {instr.get('arg2')}, {instr.get('result')}"
        )

    # --------------------------------------------------
    # HELPERS
    # --------------------------------------------------

    def _operand(self, value):
        """Return an operand string suitable for assembly."""
        if value is None:
            return "0"

        if isinstance(value, bool):
            return "1" if value else "0"

        if isinstance(value, (int, float)):
            return str(value)

        if isinstance(value, str):
            if self._is_numeric(value):
                return value

            if value == "true":
                return "1"

            if value == "false":
                return "0"

            if value == "null":
                return "0"

            if value.startswith('"') and value.endswith('"'):
                # String literals become symbol references to a data label.
                return value

            return value

        return str(value)

    def _is_numeric(self, value):
        try:
            float(value)
            return True
        except (ValueError, TypeError):
            return False

    # --------------------------------------------------
    # CONVENIENCE
    # --------------------------------------------------

    def format(self, tac_instructions):
        return self.generate(tac_instructions)