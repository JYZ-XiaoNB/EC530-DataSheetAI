## LLM Adapter (Current Implementation)

The current implementation uses a **fake LLM adapter** (rule-based mapping).

Example:

- "show all employees" → `SELECT * FROM employees`
- "how many employees" → `SELECT COUNT(*) FROM employees`

This is used to simulate LLM behavior and allow development and testing of the system pipeline.

---

## Why Use a Fake Adapter?

- Allows testing without API dependencies
- Ensures deterministic test results
- Simplifies debugging
- Focuses on system architecture and validation logic
