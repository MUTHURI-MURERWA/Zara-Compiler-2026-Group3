import sys
sys.path.insert(0, "src/symbol-table")

from symbol_table import SymbolTable, EmptyStackError, UndeclaredVariableError

#create a  symbol table object
table = SymbolTable()

#add an integer variable
table.add("age", "Integer", 20)

#retrieve info about age
result = table.retrieve("age")

#print the retrieved info
print("\nRetrieved Variable Information:")
print(result)


#FLOAT INSERTION TEST
table.add("salary", "Float", 45000.50)

result = table.retrieve("salary")

print("\nSecond test: FLOAT")
print(result)



#STRING INSERTION TESTING
table.add("studentName", "String", "Denis Muthuri")

result =  table.retrieve("studentName")

print("\nTHIRD TEST: STRING")
print(result)


# TESTING INTERGER ARRAY
table.add(
     "marks",
     "Array",
     [70, 85, 90, 65],
     element_type="Integer"
)

result = table.retrieve("marks")

print("\nTEST 4: INTERGER ARRAY")
print(result)

#TEST NUMBER 5: INTEGER STACK
table.add(
      "numbers",
      "Stack",
      [10, 20, 30],
      element_type="Integer"
)

result = table.retrieve("numbers")

print("\nFIFTH TEST: INTEGER STACK")
print(result)

#STACK PUSH
table.push("numbers", 40)

print("\nTest6: After PUSH")
print(table.retrieve("numbers"))


#TEST 7: STACK PEEK
top = table.peek("numbers")

print("\nTEST 7:STACK PEEK")
print("Top element:", top)

print("Stack after peek:", table.retrieve("numbers"))


#TEST 8: STACK POP

removed = table.pop("numbers")

print("\nTeST 8: STACK POP")
print("Removed element:", removed)

print("Stack after pop:", table.retrieve("numbers"))

# TEST 9: EMPTY STACK HANDLING

table.add(
    "emptyNumbers",
    "Stack",
    [],
    element_type="Integer"
)

print("\nTEST 9: EMPTY STACK")

try:
    table.pop("emptyNumbers")
except EmptyStackError as e:
    print("POP ERROR:", e)

try:
    table.peek("emptyNumbers")
except EmptyStackError as e:
    print("PEEK ERROR:", e)

# TEST 10: FLOAT ARRAY

table.add(
    "prices",
    "Array",
    [10.5, 25.75, 30.0, 45.25],
    element_type="Float"
)

result = table.retrieve("prices")

print("\nTEST 10: FLOAT ARRAY")
print(result)

#TEST 11: STRING ARRAY

table.add(
    "names",
    "Array",
    ["John", "Mary", "Peter", "Jane"],
    element_type="String"
)

result = table.retrieve("names")

print("\nTEST 11: STRING ARRAY")
print(result)

# TEST 12: FLOAT STACK

table.add(
    "temperatures",
    "Stack",
    [25.5, 30.75, 28.0],
    element_type="Float"
)

result = table.retrieve("temperatures")

print("\nTEST 12: FLOAT STACK")
print(result)

# TEST 13: STRING STACK

table.add(
    "languages",
    "Stack",
    ["Python", "Java", "C++"],
    element_type="String"
)

result = table.retrieve("languages")

print("\nTEST 13: STRING STACK")
print(result)

# TEST 14: SEARCHING FOR VARIABLES

print("\nTEST 14: SEARCHING FOR VARIABLES")

result = table.search("age")
print("Search result for age:", result)

result = table.search("studentName")
print("Search result for studentName:", result)

result = table.search("marks")
print("Search result for marks:", result)

# TEST 15: UPDATING VARIABLES

print("\nTEST 15: UPDATING VARIABLES")

table.update("age", 25)

print("Updated age:", table.retrieve("age"))


# TEST 16: UPDATING DIFFERENT DATA TYPES

print("\nTEST 16: UPDATING DIFFERENT DATA TYPES")

table.update("salary", 50000.75)
table.update("studentName", "John Kamau")
table.update("marks", [75, 88, 92, 80])

print("Updated salary:", table.retrieve("salary"))
print("Updated studentName:", table.retrieve("studentName"))
print("Updated marks:", table.retrieve("marks"))


# =================================
# TEST 17: INVALID DATA TYPE UPDATE
# =================================

print("\nTEST 17: INVALID DATA TYPE UPDATE")

try:
    table.update("age", "Twenty")
except Exception as e:
    print("Error successfully detected:", e)

print("Age after attempted update:", table.retrieve("age"))


# =================================
# TEST 18: INVALID ARRAY ELEMENT
# =================================

print("\nTEST 18: INVALID ARRAY ELEMENT")

try:
    table.update("marks", [75, 88, "ninety", 80])
except Exception as e:
    print("Error successfully detected:", e)

print("Marks after attempted update:", table.retrieve("marks"))


# =================================
# TEST 19: INVALID STACK ELEMENT
# =================================

print("\nTEST 19: INVALID STACK ELEMENT")

try:
    table.push("numbers", "forty")
except Exception as e:
    print("Error successfully detected:", e)

print("Stack after attempted push:", table.retrieve("numbers"))


# =================================
# TEST 20: DUPLICATE VARIABLE
# =================================

print("\nTEST 20: DUPLICATE VARIABLE")

try:
    table.add("age", "Integer", 30)
except Exception as e:
    print("Error successfully detected:", e)

print("Original age:", table.retrieve("age"))


# =================================
# TEST 21: UNDECLARED VARIABLE
# =================================

print("\nTEST 21: UNDECLARED VARIABLE")

try:
    table.retrieve("studentAge")
except Exception as e:
    print("Error successfully detected:", e)


# =================================
# TEST 22: POP FROM EMPTY STACK
# =================================

print("\nTEST 22: POP FROM EMPTY STACK")

table.add("emptyStack22", "Stack", [], element_type="Integer")

try:
    table.pop("emptyStack22")
except Exception as e:
    print("Error successfully detected:", e)

print("Empty stack:", table.retrieve("emptyStack22"))


# =================================
# TEST 23: SCOPE MANAGEMENT
# =================================

print("\nTEST 23: SCOPE MANAGEMENT")

table.enter_scope("function")

table.add("localAge", "Integer", 21)

print("Local variable:", table.retrieve("localAge"))

table.exit_scope()

try:
    table.retrieve("localAge")
except Exception as e:
    print("Error successfully detected:", e)

print("Global variable still exists:", table.retrieve("age"))


# TEST 24: NESTED SCOPE MANAGEMENT
print("\nTEST 24: NESTED SCOPE MANAGEMENT")

table.enter_scope("outer")
table.add("outerVariable", "Integer", 100)

table.enter_scope("inner")
table.add("innerVariable", "Integer", 200)

print("Inner variable:", table.retrieve("innerVariable"))
print("Outer variable from inner scope:", table.retrieve("outerVariable"))

table.exit_scope()

print("Outer variable after exiting inner scope:", table.retrieve("outerVariable"))

table.exit_scope()

try:
    table.retrieve("outerVariable")
except UndeclaredVariableError as e:
    print("SCOPE ERROR:", e)


# TEST 25: VARIABLE SHADOWING
print("\nTEST 25: VARIABLE SHADOWING")

table.add("score", "Integer", 50)

print("Global score:", table.retrieve("score"))

table.enter_scope("shadowScope")
table.add("score", "Integer", 90)

print("Local score:", table.retrieve("score"))

table.exit_scope()

print("Global score after exiting local scope:", table.retrieve("score"))



# TEST 26: CANNOT EXIT GLOBAL SCOPE
print("\nTEST 26: GLOBAL SCOPE PROTECTION")

try:
    table.exit_scope()
except Exception as e:
    print("GLOBAL SCOPE ERROR:", e)

print("Current scope:", table.current_scope())