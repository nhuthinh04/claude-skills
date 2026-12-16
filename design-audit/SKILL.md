---
name: design-audit
description: "Audit an existing research capability (a model, solver, controller, planner, data pipeline, training/inference stack) to expose what it actually does: trace the runtime path, label every consequential choice as specified / inherited / AI-selected / assumed, look for hidden information leakage, and tabulate intended vs actual behaviour. Use when the user wants to understand or verify existing code without rereading it, or asks 'what does this really do / is this consistent with the paper'."
disable-model-invocation: true
---

# Design Audit

Use this skill when the researcher wants to understand what an existing capability actually does without rereading the whole codebase.

Typical targets:
- learned dynamics model;
- controller or planner;
- observer or estimator;
- teleoperation mapper;
- simulation pipeline;
- data-generation path;
- training / inference stack;
- hardware communication capability.

The goal is inspectability, not redesign.

## 1. Establish Intended Design

Read the smallest authoritative set needed to understand intended behavior:
- project context in the project's instruction files (`AGENTS.md` / `CLAUDE.md`);
- relevant method record;
- implementation disclosure, if present;
- technical decisions;
- current configuration;
- claim or experiment context when relevant.

Separate:
- explicitly specified intent;
- inherited project conventions;
- unresolved intent.

Do not infer intent from code alone.

## 2. Identify Consequential Seams

Trace only the seams that can change scientific meaning.

For robotics / AI / control, consider:
- system boundary;
- observation / sensing;
- preprocessing and normalization;
- state or history representation;
- model architecture;
- latent or recurrent state;
- training objective;
- rollout mode;
- planner / optimizer;
- cost and constraints;
- action post-processing;
- replanning cadence;
- interpolation / hold behavior;
- warm start;
- fallback;
- plant or hardware command;
- scoring and metrics.

Skip implementation detail that cannot change interpretation.

## 3. Trace Actual Implementation

For each seam, identify:
- authoritative file and symbol;
- relevant configuration;
- runtime behavior;
- data entering and leaving the seam.

Prefer direct tracing over descriptive comments.

Where useful, express the runtime path as:

```text
observation
→ preprocessing
→ model
→ prediction
→ planner
→ action selection
→ plant / hardware
→ new observation
```

Add branches only when they materially affect behavior.

## 4. Expose Choice Provenance

For each consequential choice, classify origin:
- specified;
- inherited;
- AI-selected;
- temporary assumption;
- derived.

Examples:
- hidden size;
- history length;
- normalization;
- replanning period;
- warm start;
- fallback;
- action clipping;
- solver iterations;
- hidden-state initialization;
- interpolation;
- random seeds.

## 5. Check for Hidden Scientific Leakage

Actively look for information that the method should not have access to.

Examples:
- simulator truth entering a learned model;
- `qpos` / `qvel` used when only marker observations are allowed;
- future target information leaking into predictors;
- true disturbances entering a policy claimed to reject them through feedback;
- scoring signals reused as controller inputs;
- train/test split contamination.

Any such path is a high-priority finding.

## 6. Compare Intended vs Actual

Produce a compact table:

| Area | Intended | Actual | Origin | Status / risk |
|---|---|---|---|---|
| | | | | |

Use:
- aligned;
- consequential mismatch;
- unresolved;
- acceptable implementation choice;
- requires researcher approval.

Do not label a choice wrong merely because it was AI-selected.

## 7. Identify Paper-Relevant Details

Ask:

> Would knowing this implementation detail change how the researcher describes the method, experiment, or result?

If yes, it must be surfaced.

Typical examples:
- direct versus recursive rollout;
- replanning every tick versus every N ticks;
- post-optimization clipping;
- zero-order hold;
- fallback policy;
- teacher forcing at train time;
- privileged initialization;
- filtered versus raw observations.

## 8. Human Review Surface

Return only the consequential items requiring researcher attention.

For each:
- file and symbol;
- intended behavior;
- actual behavior;
- origin;
- why it matters;
- recommended action: accept / clarify / change / reproduce evidence.

This is the primary output of the audit.

## 9. Optional Artifact Updates

If requested, update or propose updates to:
- implementation disclosure;
- technical decision;
- method record;
- experiment compatibility notes;
- claim registry.

Do not rewrite artifacts automatically merely because the audit found a difference.

## 10. Completion

A design audit is complete when:
- consequential runtime and dataflow semantics are traceable;
- AI-selected and implicit choices are surfaced;
- intended-versus-actual mismatches are classified;
- privileged-information paths have been checked;
- the researcher has a compact review surface.

No Git commit is part of this skill.
