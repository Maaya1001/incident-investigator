# Spec: milestone 1, a thin working version without AI

**Status**: ready for review | **Date**: 2026-12-27

What and why only. No technologies, files or code.

## Goal
You break one shop service. One alert becomes one incident, one fixed safe action runs, and the shop recovers, while
nobody does anything. There is no AI yet: this proves that the path works and loses nothing before a model makes
failures harder to understand.

## Done when
1. You break the shop with one command, and orders start to fail.
2. An incident appears by itself, once, even when the alert is repeated.
3. The system applies its one safe action, and orders work again without your help.
4. If the action does not help, it is taken back and the incident says that a person is needed.
5. You stop the system in the middle and start it again. It finishes, and the action is not applied twice.
6. One command lists everything that happened in an incident, in order.
7. One command starts everything. Every PR runs the tests by itself.

## Stories
### Story 1: the shop recovers at night (priority 1)
As the owner of a shop, I want a known failure to be put right at once, so that customers can order again before I wake
up.

- **1a. Given** a working shop, **when** it is broken in the known way, **then** an incident opens and orders work again.
- **1b. Given** an open incident, **when** the same alert arrives again, **then** no second incident and no second action
  start.
- **1c. Given** an alert the system does not know, **when** it arrives, **then** nothing is changed and the incident says
  that a person is needed.
- **1d. Given** a message that does not prove where it comes from, **when** it arrives, **then** nothing is saved or
  changed.

### Story 2: a fix that does not help is taken back (priority 1)
- **2a. Given** the action was applied, **when** orders still fail after the watch time, **then** the action is undone and
  the incident says that a person is needed.
- **2b. Given** the action was applied, **when** the shop's numbers cannot be read or no orders came in, **then** the
  system does not claim success. It undoes the action and says that a person is needed.

### Story 3: a crash loses nothing (priority 2)
- **3a. Given** the system stops at any point of an incident, **when** it starts again, **then** it finishes the incident
  and the action has been applied once.

### Story 4: the developer can see what happened (priority 2)
- **4a. Given** a finished incident, **when** the developer asks for its story, **then** every step appears in order with
  its time.

## When things go wrong
- **The system is down when an alert comes**: the alert is sent again until it is received.
- **The records cannot be saved**: the alert is refused, so that it is sent again.
- **Undoing the action fails**: the incident says that a person is needed and shows what to undo by hand.

## Requirements
- **FR-001**: The system must open one incident for an alert, and add repeats to it.
- **FR-002**: The system must refuse alerts that do not carry the shared secret.
- **FR-003**: The system must apply only an action on its list, and only for the alert that the action belongs to.
- **FR-004**: The system must save how to undo an action before applying it.
- **FR-005**: The system must watch the shop after the action, and keep it only when orders work again.
- **FR-006**: The system must undo an action that did not help, and mark the incident as needing a person.
- **FR-007**: The system must continue unfinished work after a restart without applying an action twice.
- **FR-008**: The system must record every step with its time, and show the steps of one incident.
- **FR-009**: The system must not reach any part of the computer beyond the shop's switch and its own records.
- **FR-010**: One command must start everything, and every PR must run the tests.

## Success measures
- **SC-001**: From breaking the shop to the action being applied takes under 3 minutes.
- **SC-002**: In 5 runs in a row, the shop recovers 5 times, with one incident and one action each.
- **SC-003**: Stopped once at each step, the system finishes every time with one action applied.

## Questions settled
- **Does milestone 1 use AI?** No (D-009).
- **How long is the watch?** 5 minutes, as in the design. It can be shortened for demos (assumption: 5 minutes is too
  long to wait in a video).
- **Does a person hear about it?** Not yet. "Needs a person" is only recorded; messages come in milestone 5 (assumption:
  nobody depends on this system yet).

## Out of scope
- Any AI model, choosing between fixes, and a second try.
- The permanent fix: GitHub issues, PRs, and removing the temporary fix afterwards.
- The other two shop services, log search and dashboards.
- A switch that stops all automatic actions. It comes in milestone 4, before a model can choose actions.
