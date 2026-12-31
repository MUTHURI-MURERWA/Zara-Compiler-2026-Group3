import unittest

from code_generator import (
    MachineCodeGenerator,
    MachineCodeGenerationError,
)


class TestMachineCodeGenerator(unittest.TestCase):

    def setUp(self):
        self.generator = MachineCodeGenerator()

    # --------------------------------------------------
    # ARITHMETIC
    # --------------------------------------------------

    def test_add(self):
        tac = [
            {"op": "ADD", "arg1": "a", "arg2": "b", "result": "t1"}
        ]

        code = self.generator.generate(tac)

        self.assertIn("mov rax, a", code)
        self.assertIn("add rax, b", code)
        self.assertIn("mov t1, rax", code)

    def test_sub(self):
        tac = [
            {"op": "SUB", "arg1": "10", "arg2": "3", "result": "t1"}
        ]

        code = self.generator.generate(tac)

        self.assertIn("mov rax, 10", code)
        self.assertIn("sub rax, 3", code)

    def test_mul(self):
        tac = [
            {"op": "MUL", "arg1": "4", "arg2": "5", "result": "t1"}
        ]

        code = self.generator.generate(tac)

        self.assertIn("imul rax, 5", code)

    def test_div_uses_accumulator_and_cqo(self):
        tac = [
            {"op": "DIV", "arg1": "20", "arg2": "4", "result": "t1"}
        ]

        code = self.generator.generate(tac)

        self.assertIn("cqo", code)
        self.assertIn("idiv 4", code)
        self.assertIn("mov t1, rax", code)

    def test_mod_uses_remainder(self):
        tac = [
            {"op": "MOD", "arg1": "10", "arg2": "3", "result": "t1"}
        ]

        code = self.generator.generate(tac)

        self.assertIn("idiv 3", code)
        self.assertIn("mov t1, rdx", code)

    def test_constant_folded_assignment(self):
        tac = [
            {"op": "ASSIGN", "arg1": "15", "arg2": None, "result": "t1"}
        ]

        code = self.generator.generate(tac)

        self.assertIn("mov t1, 15", code)

    # --------------------------------------------------
    # RELATIONAL
    # --------------------------------------------------

    def test_greater_than(self):
        tac = [
            {"op": "GT", "arg1": "a", "arg2": "b", "result": "t1"}
        ]

        code = self.generator.generate(tac)

        self.assertIn("cmp rax, b", code)
        self.assertIn("setg al", code)
        self.assertIn("movzx rax, al", code)

    def test_equality(self):
        tac = [
            {"op": "EQ", "arg1": "x", "arg2": "5", "result": "t1"}
        ]

        code = self.generator.generate(tac)

        self.assertIn("sete al", code)

    def test_not_equal(self):
        tac = [
            {"op": "NEQ", "arg1": "x", "arg2": "5", "result": "t1"}
        ]

        code = self.generator.generate(tac)

        self.assertIn("setne al", code)

    # --------------------------------------------------
    # LOGICAL
    # --------------------------------------------------

    def test_logical_and(self):
        tac = [
            {"op": "AND", "arg1": "a", "arg2": "b", "result": "t1"}
        ]

        code = self.generator.generate(tac)

        self.assertIn("and rax, b", code)

    def test_logical_or(self):
        tac = [
            {"op": "OR", "arg1": "a", "arg2": "b", "result": "t1"}
        ]

        code = self.generator.generate(tac)

        self.assertIn("or rax, b", code)

    # --------------------------------------------------
    # UNARY
    # --------------------------------------------------

    def test_negation(self):
        tac = [
            {"op": "NEG", "arg1": "x", "arg2": None, "result": "t1"}
        ]

        code = self.generator.generate(tac)

        self.assertIn("neg rax", code)

    def test_logical_not(self):
        tac = [
            {"op": "NOT", "arg1": "x", "arg2": None, "result": "t1"}
        ]

        code = self.generator.generate(tac)

        self.assertIn("not rax", code)
        self.assertIn("and rax, 1", code)

    # --------------------------------------------------
    # CONTROL FLOW
    # --------------------------------------------------

    def test_label(self):
        tac = [
            {"op": "LABEL", "arg1": None, "arg2": None, "result": "L1"}
        ]

        code = self.generator.generate(tac)

        self.assertIn("L1:", code)

    def test_goto(self):
        tac = [
            {"op": "GOTO", "arg1": None, "arg2": None, "result": "L1"}
        ]

        code = self.generator.generate(tac)

        self.assertIn("jmp L1", code)

    def test_if_false(self):
        tac = [
            {"op": "IF_FALSE", "arg1": "cond", "arg2": None, "result": "L1"}
        ]

        code = self.generator.generate(tac)

        self.assertIn("cmp cond, 0", code)
        self.assertIn("je L1", code)

    def test_if_else_flow(self):
        tac = [
            {"op": "GT", "arg1": "x", "arg2": "5", "result": "t1"},
            {"op": "IF_FALSE", "arg1": "t1", "arg2": None, "result": "L1"},
            {"op": "ASSIGN", "arg1": "1", "arg2": None, "result": "y"},
            {"op": "GOTO", "arg1": None, "arg2": None, "result": "L2"},
            {"op": "LABEL", "arg1": None, "arg2": None, "result": "L1"},
            {"op": "ASSIGN", "arg1": "0", "arg2": None, "result": "y"},
            {"op": "LABEL", "arg1": None, "arg2": None, "result": "L2"},
        ]

        code = self.generator.generate(tac)

        self.assertIn("L1:", code)
        self.assertIn("L2:", code)
        self.assertIn("jmp L2", code)
        self.assertIn("je L1", code)

    def test_loop_flow(self):
        tac = [
            {"op": "LABEL", "arg1": None, "arg2": None, "result": "L1"},
            {"op": "LT", "arg1": "i", "arg2": "5", "result": "t1"},
            {"op": "IF_FALSE", "arg1": "t1", "arg2": None, "result": "L2"},
            {"op": "ADD", "arg1": "i", "arg2": "1", "result": "t2"},
            {"op": "ASSIGN", "arg1": "t2", "arg2": None, "result": "i"},
            {"op": "GOTO", "arg1": None, "arg2": None, "result": "L1"},
            {"op": "LABEL", "arg1": None, "arg2": None, "result": "L2"},
        ]

        code = self.generator.generate(tac)

        self.assertIn("L1:", code)
        self.assertIn("L2:", code)
        self.assertIn("jmp L1", code)

    # --------------------------------------------------
    # I/O
    # --------------------------------------------------

    def test_print(self):
        tac = [
            {"op": "PRINT", "arg1": "x", "arg2": None, "result": None}
        ]

        code = self.generator.generate(tac)

        self.assertIn("mov rdi, x", code)
        self.assertIn("call print_int", code)

    def test_input(self):
        tac = [
            {"op": "INPUT", "arg1": None, "arg2": None, "result": "t1"}
        ]

        code = self.generator.generate(tac)

        self.assertIn("call input_int", code)
        self.assertIn("mov t1, rax", code)

    # --------------------------------------------------
    # FUNCTIONS
    # --------------------------------------------------

    def test_function_declaration(self):
        tac = [
            {"op": "FUNCTION", "arg1": "multiply", "arg2": "Integer", "result": None},
            {"op": "PARAM", "arg1": "a", "arg2": "Integer", "result": None},
            {"op": "PARAM", "arg1": "b", "arg2": "Integer", "result": None},
            {"op": "MUL", "arg1": "a", "arg2": "b", "result": "t1"},
            {"op": "RETURN", "arg1": "t1", "arg2": None, "result": None},
            {"op": "END_FUNCTION", "arg1": "multiply", "arg2": None, "result": None},
        ]

        code = self.generator.generate(tac)

        self.assertIn("multiply:", code)
        self.assertIn("push rbp", code)
        self.assertIn("mov rbp, rsp", code)
        self.assertIn("pop rbp", code)
        self.assertIn("ret", code)

    def test_function_call(self):
        tac = [
            {"op": "ARG", "arg1": "4", "arg2": None, "result": None},
            {"op": "ARG", "arg1": "5", "arg2": None, "result": None},
            {"op": "CALL", "arg1": "multiply", "arg2": "2", "result": "t1"},
        ]

        code = self.generator.generate(tac)

        self.assertIn("mov rdi, 4", code)
        self.assertIn("mov rdi, 5", code)
        self.assertIn("call multiply", code)
        self.assertIn("mov t1, rax", code)

    def test_return_without_value(self):
        tac = [
            {"op": "RETURN", "arg1": None, "arg2": None, "result": None}
        ]

        code = self.generator.generate(tac)

        self.assertIn("pop rbp", code)
        self.assertIn("ret", code)

    # --------------------------------------------------
    # OBJECT-ORIENTED (ready for future translator support)
    # --------------------------------------------------

    def test_new_object(self):
        tac = [
            {"op": "NEW", "arg1": "Animal", "arg2": "16", "result": "t1"}
        ]

        code = self.generator.generate(tac)

        self.assertIn("call malloc", code)
        self.assertIn("call Animal_init", code)
        self.assertIn("mov t1, rax", code)

    def test_call_method(self):
        tac = [
            {"op": "CALL_METHOD", "arg1": "a", "arg2": "speak", "result": "t1"}
        ]

        code = self.generator.generate(tac)

        self.assertIn("mov rdi, a", code)
        self.assertIn("call a_speak", code)
        self.assertIn("mov t1, rax", code)

    # --------------------------------------------------
    # DATA SECTION
    # --------------------------------------------------

    def test_variables_emitted_in_data_section(self):
        tac = [
            {"op": "ASSIGN", "arg1": "10", "arg2": None, "result": "x"}
        ]

        code = self.generator.generate(tac)

        self.assertIn(".data", code)
        self.assertIn("x:", code)
        self.assertIn(".quad 0", code)

    def test_numeric_literals_are_not_variables(self):
        tac = [
            {"op": "ADD", "arg1": "10", "arg2": "5", "result": "t1"}
        ]

        code = self.generator.generate(tac)

        self.assertNotIn("10:", code)
        self.assertNotIn("5:", code)

    # --------------------------------------------------
    # ERROR HANDLING
    # --------------------------------------------------

    def test_invalid_instruction(self):
        with self.assertRaises(MachineCodeGenerationError):
            self.generator.generate([{"not_op": "ADD"}])

    def test_unsupported_operation(self):
        tac = [
            {"op": "UNKNOWN_OP", "arg1": "a", "arg2": "b", "result": "t1"}
        ]

        with self.assertRaises(MachineCodeGenerationError):
            self.generator.generate(tac)

    # --------------------------------------------------
    # INTEGRATION WITH OPTIMIZED TAC
    # --------------------------------------------------

    def test_full_arithmetic_program_assembly(self):
        tac = [
            {"op": "ASSIGN", "arg1": "10", "arg2": None, "result": "x"},
            {"op": "ADD", "arg1": "x", "arg2": "5", "result": "t1"},
            {"op": "ASSIGN", "arg1": "t1", "arg2": None, "result": "y"},
            {"op": "PRINT", "arg1": "y", "arg2": None, "result": None},
        ]

        code = self.generator.generate(tac)

        self.assertIn(".data", code)
        self.assertIn(".text", code)
        self.assertIn("mov x, 10", code)
        self.assertIn("add rax, 5", code)
        self.assertIn("mov t1, rax", code)
        self.assertIn("mov y, t1", code)
        self.assertIn("call print_int", code)


if __name__ == "__main__":
    unittest.main()