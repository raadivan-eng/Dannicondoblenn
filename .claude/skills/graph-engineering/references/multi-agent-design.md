# Multi-Agent System Design

Read this when the user is designing a system of agents: an orchestrator with sub-agents, delegation, tools, and shared memory. The concepts come from agent frameworks like Google ADK, but they apply equally to the Claude Agent SDK, LangGraph, CrewAI, and Claude Code subagents.

## Contents
1. What an agent is (engineering view)
2. When multiple agents beat one
3. Hierarchy
4. Description vs instruction
5. Delegation vs agent-as-tool
6. Tools
7. Shared state / memory
8. Plan-then-execute
9. Human checkpoints
10. Design checklist

---

## 1. What an agent is

An agent is a control-flow operator: a loop that calls an LLM, the LLM decides on an action, code executes that action (a tool call, a handoff), and the result goes back into the loop until the LLM signals it's done. The intelligence is in the LLM call; the execution is still code.

Strengths: reasoning, can call anything code can do, adapts via memory, easy to start because it's configured in natural language.
Costs: slow (remote LLM calls), nondeterministic, and token cost compounds across thousands of runs.

That tradeoff drives most design decisions below: use agents where you need judgment, and code everywhere else.

## 2. When multiple agents beat one

Split into multiple agents when:
- Phases of the work need different instructions and tools, and one prompt holding all of them gets confused.
- Specialists can be smaller and cheaper, with narrow prompts and fewer tools each.
- Parallel work is possible (see the diamond shape).
- You want an independent critic (see the loop shape).

Don't split when one agent with a clear prompt handles it. Every handoff is a place where context gets lost.

## 3. Hierarchy

A typical structure has three levels:

```mermaid
flowchart TD
  Root[Root / coordinator: talks to the user, routes] --> W1[Workflow agent A]
  Root --> W2[Workflow agent B]
  Root --> W3[Workflow agent C]
  W1 --> S1[Intent specialist]
  W1 --> S2[Source-selection specialist]
  W1 --> S3[Proposer + critic pair]
```

- **Root / coordinator:** introduces what's possible, figures out which workflow the user needs, delegates. Often has no tools of its own. This is a branch node.
- **Workflow agents:** own one end-to-end process and walk through its phases, usually in sequence. These are chains.
- **Specialists:** do one phase each with a narrow toolset. A proposer/critic pair is a loop.

Example (building a knowledge graph from files): the structured-data workflow runs **user intent → file suggestion → schema proposal (proposer + critic)**, and each specialist's output is the next one's input. The unstructured-data workflow reuses the first two specialists and swaps the third for entity + fact-type proposal. Reusing specialists across workflows is a good sign the boundaries are right.

## 4. Description vs instruction

Every agent (and every tool, and every skill) has two texts with different readers:

- **Description** is for *other* agents and the router: what this agent does and when to hand work to it. It's the routing signal. Vague descriptions cause misrouting.
- **Instruction** is for the agent *itself*: its purpose, how to behave, which tools it has and when to use each.

The same split exists in Claude skills: frontmatter `description` decides whether the skill loads; the body tells Claude what to do once loaded. Most of the tuning time in a multi-agent system goes into these two texts.

Good practice for both:
- Name the trigger conditions concretely, with a few examples of how users phrase them (people say goodbye as "bye", "thanks, see you", "cheers").
- In the coordinator's instruction, list each sub-agent and exactly when to delegate to it, and say explicitly not to answer those cases itself.
- Version agent names (`schema_proposer_v2`) so logs show which instructions ran.

## 5. Delegation vs agent-as-tool

Two ways for agents to interact, with different context behavior:

| | Delegation (transfer) | Agent-as-tool |
|---|---|---|
| Control | Passes to the sub-agent; it now owns the conversation | Stays with the caller; sub-agent runs and returns a result |
| Context | Sub-agent sees the conversation history | Sub-agent sees only what the caller passes in |
| Good for | Handing the user to a specialist for a multi-turn phase | A bounded subtask with a clear input and output |
| Risk | Control may not come back where you expect (a sub-agent can transfer sideways to a sibling) | Caller must write a complete brief |

Claude Code subagents behave like agent-as-tool: they start with no conversation context and return a single result. Brief them completely.

Sub-agents that can't handle a request should **escalate** (return control to the parent) rather than improvise.

## 6. Tools

- A tool is a function plus a docstring. The docstring is what the LLM reads to decide when and how to call it, so it needs: what the tool does, each argument, the return shape, and known error cases.
- Return a consistent shape, e.g. `{"status": "success", ...}` / `{"status": "error", "error_message": ...}`, so agents can branch on outcomes reliably.
- **Use query parameters, never string concatenation**, for anything that becomes SQL, Cypher, shell, or an API call. Agent-extracted values come from user text and must be treated as untrusted. Parameters keep injected text as a plain value.
- Keep toolsets small per agent. Each extra tool is another thing the LLM can pick wrongly.

## 7. Shared state / memory

Session state is a shared dictionary scoped to a session, visible to all agents and tools in it. The framework tracks updates so parallel and sequential agents see consistent values.

Two ways to write to it:
- **From a tool,** via the injected tool context (`tool_context.state["user_name"] = name`). Explicit and debuggable; preferred.
- **From an agent's output,** via an output key that saves the agent's final response into state.

Design rules:
- Decide the state schema up front: which keys exist, who writes each, who reads each. Treat it like the edges of the graph, because it is.
- Each key should have one writer. Two agents writing the same key is the false-independence bug in another form.
- Readers should handle missing keys with a sensible default (a goodbye tool that falls back to "friend" if no name was saved).
- Save **approved decisions** (the user's goal, the approved file list, the approved schema) as distinct keys. Downstream agents read these instead of re-deriving them from the chat.
- In Claude Code, the equivalent is files on disk: each phase writes its artifact to a known path.

## 8. Plan-then-execute

The most useful pattern here: reasoning agents don't build the thing, they produce a **plan** for building it. Then one deterministic tool (or a small set of them) executes the plan.

- Structured data: agents produce a *graph construction plan* (which files become which nodes/relationships, with keys).
- Unstructured data: agents produce a *knowledge extraction plan* (which entity types and fact types to extract).
- A construction tool loops over the plans: loads CSVs into the domain graph, chunks and embeds documents, extracts entities and facts, links them to the structured data.

Why it works: the expensive, nondeterministic part (LLM judgment) runs once over a small decision; the bulk work runs as code, cheap and repeatable. The plan is also a natural review checkpoint.

## 9. Human checkpoints

Put the user at transitions where a wrong decision is expensive to unwind:
- After intent capture ("here's what I understand you want, correct?").
- After selecting inputs ("these 4 of 9 files are relevant, approve?").
- After the plan, before execution.

Don't checkpoint every step; that just makes the user the bottleneck. Checkpoint before the fan-out and before anything irreversible.

## 10. Design checklist

- [ ] Each agent has one job and a small toolset.
- [ ] Every description says when to route here; every instruction says how to behave and when to use each tool.
- [ ] Coordinator lists sub-agents and delegation conditions explicitly.
- [ ] Delegation vs agent-as-tool chosen deliberately for each edge.
- [ ] State schema written down: keys, single writer, readers, defaults.
- [ ] Deterministic work is in tools/code, not LLM turns.
- [ ] Plans are produced and approved before bulk execution.
- [ ] Every loop (proposer/critic) has a max iteration count and cap behavior.
- [ ] Tool inputs from user text are parameterized.
- [ ] Human checkpoints at intent, inputs, plan.
- [ ] Verbose event logging available for debugging (who authored each event, which tool was called with what args, transfers, final-response flag).
