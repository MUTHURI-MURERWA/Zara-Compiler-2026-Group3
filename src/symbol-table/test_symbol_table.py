import sys
sys.path.insert(0, "src/symbol-table")

from symbol_table import SymbolTable, EmptyStackError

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