# Specimen-routing controller: commissioning questions

## Native specification

This is a newly constructed finite commissioning specification for a
specimen-routing controller. It has 24 distinct retained firmware modes,
three actuator commands, and one electrical reading. The complete exact
specification is `native.json`.

Each name `M01` through `M24` identifies one distinct retained firmware
mode. The names are identifiers. The `states` order fixes the row order
for every action and observation list in `native.json`.

The command `index` issues one indexing pulse; `exchange` executes the
exchange actuator once; `reverse` issues one reversal pulse. Each command
finishes before another command starts. Every command is legal in every
listed mode. For a mode at position i in `states`, entry i of an action
list is the exact mode after that command. The English command names add
no laws to those tables.

The reading `release` has values 0 and 1. A value of 1 authorizes specimen
release at that instant; 0 inhibits it. Reading the output does not change
the mode. Executing a command does not itself release a specimen.

A command sequence is executed from left to right. The empty sequence
leaves the starting mode unchanged. A reading trace records the reading
before the first command and after each completed command. There are no
other inputs, readings, autonomous transitions, or timing effects in
this model.

A commissioning logger can report the exact starting firmware mode. The
production station sees only `release`. Engineers want to know when
restart modes or command recipes can be substituted without changing
the readings used by the production station.

## Questions fixed for this trial

1. Start in `M17`. Execute
   `index exchange index reverse exchange index`.
   What is the final exact firmware mode, and what is the complete
   reading trace, including its initial reading?

2. Compare starts `M01` and `M05`. Do they give the same final `release`
   reading after every finite command sequence, including the empty
   sequence? Give a reason that covers every finite sequence. If they
   disagree, give a shortest distinguishing sequence and its two final
   readings.

3. Answer the same question for starts `M01` and `M04`.

4. Two commissioning recipes are proposed:
   recipe P is `exchange reverse`; recipe Q is `index`.
   For every possible starting mode, do P and Q give the same reading
   immediately after their respective final commands? After completing
   P or Q, the production station may execute the same additional finite
   command sequence on either result. Do the readings still agree for
   every starting mode and every such additional sequence? For any
   failure, give a starting mode, a shortest additional sequence for
   that starting mode, and the two readings.

## Native changed-rule control

A proposed service patch changes exactly one output entry:
`release` in mode `M02` becomes 1. All other output entries and every
action entry remain as specified in `native.json`.

Under that patch, answer Questions 2 and 3 again. Also determine exactly
which pairs of distinct starting modes, if any, give the same final
reading after every finite command sequence. The commissioning purpose
is to determine whether substitutions justified for the original
controller remain valid after this single service change.
