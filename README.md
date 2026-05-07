# 01 — Python Intro

Python fundamentals for a Senior JS/TS developer. Chapters (theory) + progressive projects (practice).

## Why This Project

First step in the career pivot: Frontend/Full-Stack → AI Application Engineer.
Cannot learn AI without solid Python foundation. This project fills the gaps
that a JS developer has: generators, GIL, numpy, decorators, context managers.

## Structure

```
01-python-intro/
├── python-intro/           ← chapters (ch01-ch15): basic concepts
│   ├── src/chapters/       ← runnable Python code
│   ├── docs/               ← detailed explanations (Ukrainian)
│   └── tests/
├── python_learning/        ← progressive projects (01-10)
│   ├── 01_cli_file_search/
│   ├── ...
│   └── 10_production_api/
└── docs/
    └── plan/               ← project plan, context, next steps
```

## Key Gaps Filled

| Gap (no JS equivalent) | Chapter/Project |
|------------------------|-----------------|
| Generators & yield | ch07, project 02 |
| Decorators & context managers | ch08, project 03 |
| GIL & concurrency model | ch10, project 05 |
| numpy / pandas | ch14, project 06 |
| Pydantic (vs Zod) | ch09, project 04 |
| pytest (vs Jest) | ch12, project 09 |

## Related Documentation

- [Project plan & next steps](./docs/plan/README.md)
- [Global roadmap](../../../career-path/core-track/00-roadmap.md) — Phase 0 (weeks 1-4)
- [Skill path overview](../../README.md)
- [Python track overview](../README.md)

## Next Project

After completing → [02-python-ai-intro](../02-python-ai-intro/)
