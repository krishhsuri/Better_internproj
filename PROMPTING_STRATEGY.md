# Prompting Strategy

How I structured prompts to get higher-quality AI output for this project.

## Strategy

1. **Architecture first** — Get the high-level design right before generating any code.
2. **One layer at a time** — Generate models → repositories → services → routes sequentially, not all at once.
3. **Constraints upfront** — Always include coding standards in the prompt before asking for code.
4. **Request tests alongside implementation** — Ask for tests with each service, not as an afterthought.

## Prompt Structure

Every code-generation prompt followed this template:

```
Context: [What the project is, what layer we're working on]
Task: [Exact function/class to generate]
Requirements:
  - [Specific constraints]
  - [Specific constraints]
  - [Specific constraints]
Constraints from CONSTRAINTS.md:
  - [Relevant rules]
Output format: [Python file / React component / etc.]
```

## Example: Good Prompt

```
Write a Flask route blueprint for expense CRUD. Requirements:
- Accept JSON with amount (> 0), description, date (not future), category_id (nullable)
- Validate via marshmallow schema before calling ExpenseService
- Use @jwt_required() on all endpoints
- Return 201 for creation, 200 for update/delete, 400 for validation errors
- Include error handling — never expose internal errors
- Use type hints on all function parameters
```

## Example: Bad Prompt

```
Make an expense API
```

Too vague → produces generic code that violates project constraints.

## Refinement Process

1. Generate initial code with detailed prompt
2. Review against CONSTRAINTS.md rules
3. Run existing tests to check for regressions
4. Ask AI to fix specific issues with targeted follow-up prompts
5. Manual review of edge cases

## Key Lessons

- **Specificity beats iteration.** One detailed prompt produces better code than three vague prompts with corrections.
- **Constraints prevent drift.** Including rules in every prompt keeps output consistent.
- **Test-first mindset.** Requesting tests alongside code catches issues the AI introduces.
- **Never accept blindly.** AI consistently generated `Float` for money and `pass` in except blocks — both caught in review.
