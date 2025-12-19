<!------------------------------------------------------------------------------------
   Add Rules to this file or a short description and have Kiro refine them for you:
------------------------------------------------------------------------------------->

# Steering Rules

Always follow the guidelines defined in the **Architecture Documentation Index** (`/docs/architecture/index.md`).  
When generating or updating code, tests, or documentation:

- Ensure all changes align with the architecture principles, tech stack, coding standards, and testing strategy described there.
- Update the related architecture docs when code modifications affect models, APIs, database schema, or integrations.
- Never introduce patterns, libraries, or structures outside of what is documented in the Architecture Documentation Index.

# 🚀 Project Development Rules

## 1. Communication Language

- All discussions, documentation, and commit messages **must be written in Vietnamese**.
- **Code comments** should also be written in Vietnamese to maintain consistency and ease of maintenance.

---

## 2. Project Structure

- 📂 The `cores` directory is a **shared submodule** across all microservices.
- ❌ **Do not modify** any code inside `cores`.
- ❌ **No tests are required** for the code inside `cores`.

---
