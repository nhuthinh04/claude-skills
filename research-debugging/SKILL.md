---
name: research-debugging
disable-model-invocation: true
description: "Disciplined debugging for research code (simulation, numerical solvers, learning, control, hardware-facing workflows). Use whenever a concrete bug, failure, regression, instability, wrong or surprising number, or performance problem must be diagnosed: build a tight reproduction, minimize it, rank falsifiable hypotheses, instrument one question at a time, fix at the right seam without relaxing the success criterion, then re-verify. Use it even when the user only says 'why is this wrong / why does this diverge / it stopped working'."
---

# Research Debugging

Use this skill when a concrete bug, failure, regression, instability, mismatch, or performance problem must be diagnosed.

This skill owns the debugging procedure only. Repository authority, scientific integrity, Git policy and artifact rules remain owned by the project's instruction files (`AGENTS.md` / `CLAUDE.md`, if present) and any project documents they point to (method records, implementation disclosure, technical decisions, claim registry).

## 1. State the Symptom

Record the exact observed failure.

Distinguish:
- execution failure;
- numerical failure;
- scientific failure;
- performance regression;
- hardware or communication failure;
- expected behavior that is merely surprising.

Do not begin from a preferred cause.

## 2. Build a Tight Feedback Loop

Create the smallest agent-runnable procedure that can reliably expose the exact symptom.

Prefer, where applicable:
- a failing test at the correct behavioral seam;
- deterministic replay of a recorded input or trajectory;
- a minimal simulation or CLI harness;
- a differential comparison against a known-good state;
- a fixed-seed repeated trial;
- targeted instrumentation around the failing path.

A valid loop must be specific to the reported symptom, deterministic enough to reason from, fast enough to rerun repeatedly, and already executed at least once.

If no such loop can be constructed, report that limitation before forming strong causal claims.

## 3. Minimize

Reduce the reproduction while preserving the failure.

Remove one factor at a time:
- inputs;
- modules;
- configuration;
- timing conditions;
- model variants;
- numerical complexity;
- hardware dependencies.

Stop when remaining elements are plausibly load-bearing.

## 4. Form Ranked Hypotheses

Generate a short ranked set of falsifiable hypotheses.

For each:
- suspected mechanism;
- predicted observation if true;
- smallest test that could falsify it.

For robotics/control/learning failures, explicitly consider where relevant:
- frame or convention mismatch;
- timing / buffering / sampling;
- initialization or warm start;
- solver convergence;
- action hold / interpolation;
- model rollout semantics;
- normalization;
- hidden-state handling;
- clipping / saturation;
- numerical stiffness or timestep;
- communication latency;
- stale state or command reuse.

Do not expand the search space merely because more hypotheses are possible.

## 5. Instrument One Question at a Time

Add only instrumentation that discriminates between current hypotheses.

Prefer observing consequential seams:
- sensor or observation output;
- preprocessing;
- state estimator;
- model input/output;
- planner input/output;
- action selection;
- plant or hardware command;
- score or metric computation.

Avoid broad logging that produces volume without discrimination.

Temporary instrumentation must be easy to remove.

## 6. Fix at the Correct Seam

Apply the smallest fix that addresses the identified mechanism.

Do not:
- silently change the scientific objective;
- relax a success criterion to make the bug disappear;
- add a fallback that merely hides the failure;
- change unrelated architecture during the fix.

If the fix changes consequential semantics, update the appropriate implementation disclosure or technical decision artifact.

## 7. Regression

Re-run:
1. the minimized reproduction;
2. the original reproduction;
3. relevant existing tests or representative workflow checks.

If a stable behavioral seam exists, preserve a regression test there.

Distinguish:
- code verified;
- workflow verified;
- scientifically reproduced.

Do not call a scientific result reproduced unless the evidence-producing protocol was actually rerun.

## 8. Cleanup

Before completion:
- remove temporary instrumentation;
- remove throwaway debug artifacts unless intentionally retained;
- record unresolved hypotheses;
- update the local change ledger when substantial uncommitted work was performed.

## 9. Handoff

Report:
- Symptom
- Reproduction
- Cause
- Fix
- Validation actually performed
- Scientific or behavioral impact
- Evidence compatibility
- Unresolved
- Files / symbols worth human inspection
- Git state

Leave work uncommitted unless the researcher explicitly requests a commit.
