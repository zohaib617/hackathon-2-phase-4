---
id: 1
title: "Update Constitution to AI-Powered Todo App"
stage: "constitution"
date: "2026-01-23"
surface: "agent"
model: "Claude Sonnet 4.5"
feature: "none"
branch: "main"
user: "user"
command: "/sp.constitution"
labels: ["constitution", "ai", "todo-app"]
links:
  spec: null
  ticket: null
  adr: null
  pr: null
files:
  - ".specify/memory/constitution.md"
  - "history/prompts/constitution/1-update-ai-powered-constitution.constitution.prompt.md"
tests: []
---

# Update Constitution to AI-Powered Todo App

## PROMPT_TEXT
/sp.constitution
(update constitution)
Project Name: Multi-User AI-Powered Todo Full-Stack Web Application (Phase III)

Development Mode: Spec-Driven Development (Spec-Kit Plus + Claude Code) | Agentic Dev Stack Workflow

Repository Type: Monorepo (Frontend: /frontend, Backend: /backend, Specs: /specs)

CORE OBJECTIVE
Upgrade the existing multi-user Todo application into an AI-powered chatbot ecosystem. The system will allow users to manage tasks through natural language via an MCP (Model Context Protocol) server and OpenAI Agents SDK, maintaining strict statelessness and multi-user isolation.

NON-NEGOTIABLE PRINCIPLES
Spec is Law: No manual coding. All implementation via Claude Code based on approved specs.


Stateless Architecture: Neither the FastAPI server nor the MCP tools will hold session state; all conversation history and task data must persist in Neon PostgreSQL.

User Isolation & Security: Every tool call and API request must verify the user_id. AI agents must only access tasks belonging to the authenticated user.


Protocol Adherence: Use the Official MCP SDK for tool definitions and OpenAI Agents SDK for agent logic.

CORE FEATURES (MANDATORY)
1. Conversational AI Interface

Frontend: Integrate OpenAI ChatKit for a seamless chat experience.


Natural Language Processing: Support commands for creating, listing, updating, completing, and deleting tasks (e.g., "Add a task to buy milk" or "What's pending?").

2. MCP Server & Tools

Stateless Tools: Implement add_task, list_tasks, complete_task, delete_task, and update_task as MCP tools.


Tool Logic: Tools must interact with the database via SQLModel and return structured JSON responses.

3. Agentic Workflow

Agent Logic: Use OpenAI Agents SDK (Agent + Runner) to orchestrate tool calls based on user intent.


Context Management: For every request, fetch conversation history from the DB, run the agent, and store the new message/response cycle.

TECHNOLOGY STACK (STRICT)

Frontend: Next.js (App Router), Tailwind CSS, OpenAI ChatKit.


Backend: Python FastAPI.


AI Framework: OpenAI Agents SDK & Official MCP SDK.


Database/ORM: Neon Serverless PostgreSQL with SQLModel.


Auth: Better Auth (User-bound task management).

DATABASE MODELS (REVISED)

Task: user_id, id, title, description, completed, priority, due_date, timestamps.


Conversation: user_id, id, created_at, updated_at.


Message: user_id, id, conversation_id, role (user/assistant), content, created_at.

DEPLOYMENT & SECURITY

Domain Allowlist: Production frontend URLs must be added to OpenAI's security allowlist.

Environment Variables: Must include NEXT_PUBLIC_OPENAI_DOMAIN_KEY, OPENAI_API_KEY, and DATABASE_URL.

## RESPONSE_TEXT
Updated the constitution file to reflect the transformation of the multi-user Todo application into an AI-powered chatbot ecosystem. Key changes include:

1. Updated the project name to "Multi-User AI-Powered Todo Full-Stack Web Application Constitution"
2. Enhanced the "User Isolation & Security" principle to emphasize AI agent security
3. Added "Stateless Architecture" principle to reflect the new requirements
4. Updated the technology stack to include OpenAI ChatKit, OpenAI Agents SDK, and Model Context Protocol (MCP) SDK
5. Expanded API contracts to include AI-powered conversational endpoints
6. Added new core features including Conversational AI Interface, MCP Server & Tools, and Agentic Workflow
7. Updated data ownership rules to reflect the new database models (user_id instead of owner_id) and include conversation/message tables
8. Enhanced success criteria to include AI-specific requirements
9. Updated version to 2.0.0 to reflect major changes

These updates align the constitution with the new project objectives of creating an AI-powered todo application with natural language processing capabilities.

## OUTCOME
The constitution has been successfully updated to reflect the AI-powered todo application requirements. All changes maintain the core principles of security, user isolation, and spec-driven development while incorporating the new AI technologies and features.

## EVALUATION
The updated constitution maintains all original security and architectural principles while extending them to cover the new AI-powered features. The changes are comprehensive and aligned with the project requirements for an AI-powered todo application with MCP server integration and OpenAI Agents SDK.