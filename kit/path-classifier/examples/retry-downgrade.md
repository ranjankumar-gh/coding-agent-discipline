# Path record

Task: retry the sync client's upload when the server returns a 503.

## Questions

- [x] kept: the code will be kept (merged, shipped, or built on by a later task)
- [x] acted-on: someone will merge, deploy, or close a ticket on it without rechecking
- [ ] spec: it changes an interface, a data format, or what an approved spec states
- [ ] boundary: the work crosses a context boundary (new session, subagent, handoff)
- [ ] unattended: a loop will run with nobody watching

## Path log

- bounded (kept): classified before work started
- architectural (spec): a 503 can follow a stored upload; the fix adds a key to upload()
- bounded (kept): retry only on connection errors, then it stays a one-liner
