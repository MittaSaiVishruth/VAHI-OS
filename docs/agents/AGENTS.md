# VAHI OS Agent Architecture

## 1. Orchestrator Agent
Receives user requests, classifies intent, routes tasks, merges outputs, and maintains conversation state.

## 2. Memory Agent
Stores user profile, goals, preferences, deadlines, learning style, and prior tasks.

## 3. Planner Agent
Breaks large goals into actionable steps and schedules work.

## 4. Study Mentor Agent
Builds study plans, revision tracks, quizzes, and topic summaries.

## 5. Assignment Copilot Agent
Explains assignment requirements, drafts solutions, and suggests next steps.

## 6. Research Agent
Searches the web, summarizes sources, and returns evidence-backed answers.

## 7. Gmail Agent
Reads inbox items, extracts deadlines, drafts replies, and surfaces action items.

## 8. Calendar Agent
Creates or updates study sessions, reminders, and time blocks.

## 9. Coding Agent
Generates code in multiple languages and explains implementation choices.

## 10. Code Review Agent
Checks style, structure, correctness, and maintainability.

## 11. Debug Agent
Analyzes errors, suggests fixes, and helps repair broken code.

## 12. Relax Agent
Finds and launches music or videos for focus and recovery.

## A2A Message Format
```json
{
  "sender": "PlannerAgent",
  "receiver": "CalendarAgent",
  "task": "SCHEDULE_SESSION",
  "context": {
    "goal": "Prepare for DSA exam",
    "time_window": "next 7 days"
  }
}
```

## Routing Principles
- Keep each agent narrow and specialized.
- Use the Orchestrator for coordination.
- Pass structured context, not raw chat history.
- Require confirmation for high-risk actions.

## Minimum Demo Agents
- Orchestrator
- Memory
- Planner
- Gmail
- Calendar
- Research
- Evaluation
- Security
