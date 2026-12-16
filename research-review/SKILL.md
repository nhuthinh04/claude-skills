---
name: research-review
description: "Review a concrete change (working-tree diff, branch, commit range, pull request) for research code on three axes: engineering, the requested specification, and scientific semantics (boundary conditions, units, metric definitions, success criteria, data inclusion, training vs inference, evidence comparability). Use when the user asks to review, check or audit a change, or wants to know whether an edit silently changed what a method, experiment or result means."
disable-model-invocation: true
---

# Research Review

Use this skill to review a concrete change set: working-tree diff, branch, pull request, commit range, or another fixed implementation delta.

This skill does not own repository standards or scientific definitions. Read the authoritative project sources (the project's instruction files (`AGENTS.md` / `CLAUDE.md`, if present) and any project documents they point to (method records, implementation disclosure, technical decisions, claim registry)) instead of restating them.

## 1. Pin the Review Boundary

Identify exactly what is being reviewed.

Examples:
- working tree versus `HEAD`;
- branch versus merge base;
- commit range;
- pull request diff.

Do not mix unrelated pre-existing changes into the review target.

## 2. Identify Authority Sources

Locate only sources relevant to the change:
- the project's instruction files (`AGENTS.md` / `CLAUDE.md`);
- project context and authoritative commands;
- method records;
- implementation disclosure;
- relevant experiment or study protocol;
- claim registry;
- technical decisions;
- originating user request, issue, or specification.

If an intended behavior cannot be established, mark it unresolved rather than guessing.

## 3. Review Axis A — Engineering

Check whether the change:
- preserves clear ownership and dependency direction;
- avoids duplicated scientific logic;
- keeps reusable logic out of thin runners where appropriate;
- exposes consequential configuration instead of burying it;
- handles errors and invalid states explicitly;
- remains testable at meaningful seams;
- introduces unnecessary abstraction or parallel implementations;
- leaves stale or dead paths active.

Report only material findings.

## 4. Review Axis B — Requested Specification

Compare the change against what was actually requested.

Look for:
- missing requirements;
- partial implementations;
- behavior not requested;
- scope creep;
- implicit substitutions;
- renamed objectives;
- fallback behavior that changes the intended task.

Do not treat an elegant implementation as correct if it implements a different requirement.

## 5. Review Axis C — Scientific Semantics

This axis is mandatory for research-affecting code.

Inspect where relevant:
- system boundary;
- state, observation, and action definitions;
- coordinate frames and units;
- sensing and privileged information;
- sampling and replanning rates;
- model architecture and rollout semantics;
- training versus inference behavior;
- initialization and hidden-state handling;
- planner objective and constraints;
- clipping, saturation, and fallback;
- metric definitions;
- success / failure criteria;
- data inclusion / exclusion;
- numerical settings that affect interpretation;
- physical boundary conditions;
- evidence comparability.

Flag any change that would alter how the method, experiment, result, or claim should be described.

## 6. Semantic Regression Table

For consequential changes, explicitly classify:

| Contract | Status |
|---|---|
| Observation contract | unchanged / changed / unclear |
| Action contract | unchanged / changed / unclear |
| State definition | unchanged / changed / unclear |
| Runtime / replanning semantics | unchanged / changed / unclear |
| Training / inference semantics | unchanged / changed / unclear |
| Success metric | unchanged / changed / unclear |
| Physical boundary conditions | unchanged / changed / unclear |
| Evidence compatibility | preserved / partial / invalidated / unclear |

Only include rows relevant to the reviewed change.

## 7. Researcher Review Surface

Reduce the review to the smallest set of consequential points the researcher should inspect manually.

For each point:
- file and symbol;
- what changed;
- why it matters;
- whether it is specified, inherited, or AI-selected;
- potential scientific consequence.

Do not ask the researcher to reread the whole codebase.

## 8. Report

Return findings grouped as:
- Engineering
- Specification
- Scientific semantics

Then state:
- highest-impact issue in each axis;
- evidence requiring reproduction;
- unresolved intent;
- files / symbols for human inspection;
- Git state.

Do not commit as part of review.
