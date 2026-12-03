# Zara Compiler - Symbol Table

## Introduction

The Symbol Table stores and manages variables declared in Zara programs.

## Supported Data Types

- Integer: Whole numbers.
- Float: Decimal numbers.
- String: Text.
- Array: Collections of elements of a specified type.
- Stack: Collections supporting stack operations.

## Main Operations

- add(): Declares a variable.
- search(): Searches for a variable.
- retrieve(): Retrieves variable information.
- update(): Updates a variable value.
- display(): Displays stored variables.
- enter_scope(): Enters a new scope.
- exit_scope(): Exits the current scope.
- push(): Adds an element to a Stack.
- pop(): Removes the top Stack element.
- peek(): Reads the top Stack element.

## Error Handling

Detects duplicate declarations, undeclared variables, invalid data types, incompatible values, invalid collection elements and attempts to pop from an empty Stack.

## Testing

Tests are in test_symbol_table.py. They cover declarations, retrieval, updating, Stack operations, error handling and scope management.

## Running the Tests

From the project root, run:

python src/symbol-table/test_symbol_table.py

## Implementation Language

Python
