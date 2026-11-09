# Path record

Task: <the task in one line>

## Questions

- [ ] kept: the code will be kept (merged, shipped, or built on by a later task)
- [ ] acted-on: someone will merge, deploy, or close a ticket on it without rechecking
- [ ] spec: it changes an interface, a data format, or what an approved spec states
- [ ] boundary: the work crosses a context boundary (new session, subagent, handoff)
- [ ] unattended: a loop will run with nobody watching

## Path log

- spike: classified before work started

<!--
How to fill it in

Answer every question before work starts. Tick a box with [x]. Each yes sets a floor:

| Question   | Disturbance it looks for                            | Floor if yes  |
|------------|-----------------------------------------------------|---------------|
| kept       | the disturbances later tasks bring to kept code     | bounded       |
| acted-on   | the author's blind spot                             | bounded       |
| spec       | a contradicting instruction                         | architectural |
| boundary   | a context boundary                                  | architectural |
| unattended | a long unattended run                               | architectural |

The path is the highest floor. With no yes the task is a spike: its code is thrown away.

The path log is append-only. Its last line is the path the task is on now. Every line
above spike names, in parentheses, the question whose yes sets that path, and says what
was seen: a file in the diff, a signature that must change, a compaction, a spec line.
A feeling that the task is big is not a sensor.

A line may never be lower than one before it. A smaller task is a new task: close this
record with what was found, and start a new record for the next task.

Check the record with:

    python kit/path-classifier/classify.py <this file>

The checker sees whether the record is consistent and whether the ratchet held. It cannot
see whether an answer is true. Commit the record with the work, so a deleted log line
shows in the diff a reviewer reads.
-->
