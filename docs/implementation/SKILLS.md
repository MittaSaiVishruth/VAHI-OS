# VAHI OS Skills Library

## What is a Skill?
A skill is a reusable, well-scoped capability that an agent can invoke to complete a specific task.

## Recommended Skills
### planning_skill
Break a goal into milestones and tasks.

### study_skill
Generate a study roadmap, revision notes, and quizzes.

### assignment_skill
Interpret assignment instructions and suggest a completion plan.

### research_skill
Search and summarize sources.

### gmail_skill
Summarize emails and extract action items.

### calendar_skill
Schedule work blocks and reminders.

### coding_skill
Generate code for a requested language.

### review_skill
Check code quality and readability.

### debug_skill
Explain errors and propose fixes.

### relax_skill
Find music or videos for focus or relaxation.

## Skill Metadata Example
```yaml
name: study_skill
description: Build study plans and revision help for a topic.
inputs:
  - topic
  - deadline
outputs:
  - study_plan
  - summary
  - quiz
evaluation:
  - coverage
  - usefulness
  - correctness
```

## Skill Design Rules
- One skill, one purpose
- Keep outputs structured
- Prefer clear inputs
- Add evaluation criteria for each skill
