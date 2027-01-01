# Week 10 - Machine Code Generation

## Work Completed

- Implemented the machine-code generator (`src/machine-code/code_generator.py`).
- Translates Three-Address Code (TAC) into abstract x86-64-style assembly.
- Supported TAC operations:
  - Arithmetic: `ADD`, `SUB`, `MUL`, `DIV`, `MOD`.
  - Relational: `GT`, `LT`, `GTE`, `LTE`, `EQ`, `NEQ`.
  - Logical: `AND`, `OR`, `NOT`.
  - Unary: `NEG`, `NOT`.
  - Assignment: `ASSIGN`.
  - Control flow: `LABEL`, `GOTO`, `IF_FALSE`.
  - Functions: `FUNCTION`, `END_FUNCTION`, `PARAM`, `ARG`, `CALL`, `RETURN`.
  - I/O: `PRINT`, `INPUT`.
  - Object-oriented (ready): `NEW`, `CALL_METHOD`.
- Added automated tests (`src/machine-code/test_code_generator.py`).
- Documented the module (`src/machine-code/README.md`).

## Design Notes

- Target is abstract x86-64-style assembly (text output), not a runnable binary.
- `rax` is the primary accumulator; `rbx`/`rcx` are reserved for future scratch use.
- Variables are emitted in a `.data` section as `.quad 0` labels.
- Labels are passed through directly (`L1:` / `jmp L1`).
- Functions emit `push rbp` / `mov rbp, rsp` prologues and `pop rbp` / `ret` epilogues.
- Object-oriented `NEW` and `CALL_METHOD` handlers are present but not yet exercised, since the translator does not emit them (Week 9 Option C).

## Testing

Run from the project root:

```powershell
python -m unittest discover -s src/machine-code -p "test_code_generator.py" -v
