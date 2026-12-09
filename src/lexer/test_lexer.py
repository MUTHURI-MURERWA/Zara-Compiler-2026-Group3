
from lexer import Lexer, LexicalError


# ==========================================
# TESTING UTILITIES
# ==========================================

passed = 0
failed = 0


def run_test(test_name, test_function):
    global passed, failed

    print(f"\n{test_name}")
    print("-" * 50)

    try:
        test_function()
        print("RESULT: PASSED")
        passed += 1

    except Exception as error:
        print("RESULT: FAILED")
        print("Reason:", error)
        failed += 1


# ==========================================
# TEST 1: DATA TYPES
# ==========================================

def test_data_types():

    source = "Integer Float String Array Stack"

    lexer = Lexer(source)
    tokens = lexer.tokenize()

    expected = [
        "DATA_TYPE",
        "DATA_TYPE",
        "DATA_TYPE",
        "DATA_TYPE",
        "DATA_TYPE"
    ]

    actual = [token.type for token in tokens]

    assert actual == expected, actual

    lexer.display_tokens()


# ==========================================
# TEST 2: RESERVED KEYWORDS
# ==========================================
def test_keywords():

    source = (
        "if else do while for break continue "
        "return function print input true false null"
    )

    lexer = Lexer(source)
    tokens = lexer.tokenize()

    expected = [
        "IF", "ELSE", "DO", "WHILE", "FOR",
        "BREAK", "CONTINUE", "RETURN",
        "FUNCTION", "PRINT", "INPUT",
        "BOOLEAN_LITERAL", "BOOLEAN_LITERAL",
        "NULL_LITERAL"
    ]

    actual = [token.type for token in tokens]

    assert actual == expected, actual

    lexer.display_tokens()

# ==========================================
# TEST 3: IDENTIFIERS
# ==========================================

def test_identifiers():

    source = "age studentName total_marks _value"

    lexer = Lexer(source)
    tokens = lexer.tokenize()

    assert all(
        token.type == "IDENTIFIER"
        for token in tokens
    )

    lexer.display_tokens()


# ==========================================
# TEST 4: LITERALS
# ==========================================

def test_literals():

    source = '25 45.50 "Hello Zara" true false'

    lexer = Lexer(source)
    tokens = lexer.tokenize()

    expected = [
        "INTEGER_LITERAL",
        "FLOAT_LITERAL",
        "STRING_LITERAL",
        "BOOLEAN_LITERAL",
        "BOOLEAN_LITERAL"
    ]

    actual = [token.type for token in tokens]

    assert actual == expected, actual

    lexer.display_tokens()


# ==========================================
# TEST 5: ARITHMETIC OPERATORS
# ==========================================

def test_arithmetic_operators():

    source = "+ - * / %"

    lexer = Lexer(source)
    tokens = lexer.tokenize()

    assert all(
        token.type == "ARITHMETIC_OPERATOR"
        for token in tokens
    )

    lexer.display_tokens()


# ==========================================
# TEST 6: ASSIGNMENT OPERATORS
# ==========================================

def test_assignment_operators():

    source = "= += -= *= /="

    lexer = Lexer(source)
    tokens = lexer.tokenize()

    assert all(
        token.type == "ASSIGNMENT_OPERATOR"
        for token in tokens
    )

    lexer.display_tokens()


# ==========================================
# TEST 7: COMPARISON OPERATORS
# ==========================================

def test_comparison_operators():

    source = "== != > < >= <="

    lexer = Lexer(source)
    tokens = lexer.tokenize()

    assert all(
        token.type == "COMPARISON_OPERATOR"
        for token in tokens
    )

    lexer.display_tokens()


# ==========================================
# TEST 8: LOGICAL OPERATORS
# ==========================================

def test_logical_operators():

    source = "&& || !"

    lexer = Lexer(source)
    tokens = lexer.tokenize()

    assert all(
        token.type == "LOGICAL_OPERATOR"
        for token in tokens
    )

    lexer.display_tokens()


# ==========================================
# TEST 9: INCREMENT AND DECREMENT
# ==========================================

def test_increment_operators():

    source = "++ --"

    lexer = Lexer(source)
    tokens = lexer.tokenize()

    assert all(
        token.type == "INCREMENT_OPERATOR"
        for token in tokens
    )

    lexer.display_tokens()


# ==========================================
# TEST 10: SEPARATORS
# ==========================================

def test_separators():

    source = "( ) { } [ ] ; , ."

    lexer = Lexer(source)
    tokens = lexer.tokenize()

    expected = [
        "LPAREN", "RPAREN",
        "LBRACE", "RBRACE",
        "LBRACKET", "RBRACKET",
        "SEMICOLON", "COMMA", "DOT"
    ]

    actual = [token.type for token in tokens]

    assert actual == expected, actual

    lexer.display_tokens()


# ==========================================
# TEST 11: COMMENTS
# ==========================================

def test_comments():

    source = """
    // This is a Zara comment
    Integer age = 25; // Another comment
    """

    lexer = Lexer(source)
    tokens = lexer.tokenize()

    values = [token.value for token in tokens]

    assert "//" not in values
    assert "Integer" in values
    assert "age" in values
    assert "25" in values

    lexer.display_tokens()


# ==========================================
# TEST 12: WHITESPACE
# ==========================================

def test_whitespace():

    source = "Integer    age\t=\t25;"

    lexer = Lexer(source)
    tokens = lexer.tokenize()

    expected = [
        "Integer", "age", "=", "25", ";"
    ]

    actual = [token.value for token in tokens]

    assert actual == expected, actual


# ==========================================
# TEST 13: LINE AND COLUMN TRACKING
# ==========================================

def test_line_column():

    source = "Integer age = 25;\nFloat salary = 45.50;"

    lexer = Lexer(source)
    tokens = lexer.tokenize()

    assert tokens[0].line == 1
    assert tokens[0].column == 1

    assert tokens[5].line == 2
    assert tokens[5].column == 1

    lexer.display_tokens()


# ==========================================
# TEST 14: TOKEN STRUCTURE
# ==========================================

def test_token_structure():

    source = "Integer age = 25;"

    lexer = Lexer(source)
    tokens = lexer.tokenize()

    token = tokens[0]

    assert hasattr(token, "type")
    assert hasattr(token, "value")
    assert hasattr(token, "line")
    assert hasattr(token, "column")

    print("Token type:", token.type)
    print("Token value:", token.value)
    print("Token line:", token.line)
    print("Token column:", token.column)


# ==========================================
# TEST 15: ILLEGAL CHARACTER
# ==========================================

def test_illegal_character():

    source = "Integer age = 25 @;"

    lexer = Lexer(source)

    try:
        lexer.tokenize()

    except LexicalError as error:
        print("Correctly detected:", error)
        assert "line 1, column 18" in str(error)
        return

    raise AssertionError("Illegal character was not detected.")


# ==========================================
# TEST 16: ILLEGAL CHARACTER ON NEW LINE
# ==========================================

def test_illegal_character_new_line():

    source = "Integer age = 25;\n@"

    lexer = Lexer(source)

    try:
        lexer.tokenize()

    except LexicalError as error:
        print("Correctly detected:", error)
        assert "line 2, column 1" in str(error)
        return

    raise AssertionError("Illegal character was not detected.")


# ==========================================
# TEST 17: COMPLETE ZARA PROGRAM
# ==========================================

def test_complete_program():

    source = """
    // Zara sample program

    Integer age = 25;
    Float salary = 45000.50;
    String studentName = "Denis";

    if (age >= 18 && salary > 1000) {
        print(studentName);
    } else {
        print("Not eligible");
    }
    """

    lexer = Lexer(source)
    tokens = lexer.tokenize()

    assert len(tokens) > 0

    print("Total tokens recognised:", len(tokens))
    lexer.display_tokens()


# ==========================================
# RUN ALL TESTS
# ==========================================

print("\n==========================================")
print("       ZARA LEXER COMPREHENSIVE TESTS")
print("==========================================")

run_test("TEST 1: DATA TYPES", test_data_types)
run_test("TEST 2: RESERVED KEYWORDS", test_keywords)
run_test("TEST 3: IDENTIFIERS", test_identifiers)
run_test("TEST 4: LITERALS", test_literals)
run_test("TEST 5: ARITHMETIC OPERATORS", test_arithmetic_operators)
run_test("TEST 6: ASSIGNMENT OPERATORS", test_assignment_operators)
run_test("TEST 7: COMPARISON OPERATORS", test_comparison_operators)
run_test("TEST 8: LOGICAL OPERATORS", test_logical_operators)
run_test("TEST 9: INCREMENT AND DECREMENT", test_increment_operators)
run_test("TEST 10: SEPARATORS", test_separators)
run_test("TEST 11: COMMENTS", test_comments)
run_test("TEST 12: WHITESPACE", test_whitespace)
run_test("TEST 13: LINE AND COLUMN TRACKING", test_line_column)
run_test("TEST 14: TOKEN STRUCTURE", test_token_structure)
run_test("TEST 15: ILLEGAL CHARACTER", test_illegal_character)
run_test("TEST 16: ILLEGAL CHARACTER ON NEW LINE", test_illegal_character_new_line)
run_test("TEST 17: COMPLETE ZARA PROGRAM", test_complete_program)


# ==========================================
# FINAL TEST SUMMARY
# ==========================================

print("\n==========================================")
print("             FINAL TEST SUMMARY")
print("==========================================")

print("Tests passed:", passed)
print("Tests failed:", failed)
print("Total tests:", passed + failed)

if failed == 0:
    print("\nALL LEXER TESTS PASSED SUCCESSFULLY!")

else:
    print("\nSOME LEXER TESTS FAILED.")
