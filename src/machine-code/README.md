## Limitations

- The target is abstract x86-64-style assembly; it is not assembled or executed.
- No register allocation: `rax` is always used as the accumulator, and variables live in memory.
- Stack-frame layout is minimal (`push rbp` / `mov rbp, rsp` / `pop rbp`).
- Collection and member-access TAC operations (`ARRAY_CREATE`, `STACK_PUSH`, `MEMBER_LOAD`, etc.) are emitted as `# TODO` placeholders.
- String literals are treated as symbol references rather than emitting an actual `.rodata` section.
- Object-oriented TAC operations (`NEW`, `CALL_METHOD`) are handled by the generator but not yet emitted by the translator (deferred from Week 9 Option C).
- Register conventions are fixed: `rax` accumulator, `rdi` first argument; no support for multi-argument calls beyond the first parameter.

## Conclusion

The machine-code module translates Zara TAC into abstract x86-64-style assembly covering arithmetic, relational, logical, unary, control-flow, I/O, function, and object-oriented instructions. It completes the target-code generation phase for Week 10 and integrates cleanly with the existing TAC and optimization modules.
