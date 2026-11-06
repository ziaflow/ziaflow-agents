# Evaluation Planner Guide (pytest-agent-evals)

## Overview
This guide provides a structured approach to clarify evaluation requirements for agents built with **Microsoft Agent Framework** (`agent_framework.Agent` or `agent_framework.WorkflowAgent`). Evaluation uses the `pytest-agent-evals` plugin — a pytest-based framework integrated with VS Code Test Explorer and Foundry Toolkit (formerly AI Toolkit, or AITK).

> **Prerequisite**: The agent under test MUST be built with Microsoft Agent Framework. If not, inform the user and skip evaluation.

## Required Evaluation Information

1. **Evaluation Metrics** — What to evaluate (max 3 unless user specifies more)
2. **Test Dataset** — Input queries (JSONL file or generate)

> **Note**: No need to clarify responses or runtime. The pytest plugin automatically runs the agent to collect responses and executes locally.

## Clarification Process

### Step 1: Initial Assessment
Start by checking if required information is already available:

**Check User Input:**
- Review the current conversation for any mentioned evaluation objectives
- Look for query examples, datasets, or evaluation metrics mentioned

**Check Workspace:**
- Scan for existing query files (*.jsonl files)
- Check for evaluation scripts or configurations

### Step 2: Echo Existing Information
Present what information is required and what's already available:

```
🕵️‍♂️ These are the required details to set up evaluation:

- **Evaluation Metrics**: What to measure (e.g., task adherence, relevance, tool accuracy)
- **Test Dataset**: JSONL file with input queries for testing

I found the following:
- Evaluation Metrics: [Any evaluation objectives mentioned or "❌ Missing - need to clarify"]
- Test Dataset: [Query files if found or "❌ Missing - need to clarify"]

Let me help you clarify the remaining details.
```

### Step 3: Clarify Missing Information

#### For Missing Evaluation Metrics:
**Echo clarification header:**
```
## 📊 Clarifying Evaluation Metrics

Let me analyze your app and suggest the right evaluation metrics for your use case.
```

**Tell user the way to provide information:**
```
[Analyze user's application context, requirements, and scenario]
[Follow the Metric Suggestion Guidelines below]

Based on your [specific request OR application type], here are the recommended evaluation metrics:
- [Metric 1]: [Description]
- [Metric 2]: [Description]
- [Metric 3]: [Description] (only if needed per guidelines)

These metrics are tailored to evaluate [the specific aspects user mentioned OR the key aspects of your application].
```

**Ask for confirmation (MANDATORY USER CONSULTATION):**
```
**❓ Should I proceed with the suggested evaluation metrics above?**

- ✅ Yes, use the suggested evaluation metrics (default)
- ❌ No, I'll describe my own evaluation metrics

Let me know if you'd like to proceed with the default suggested metrics or provide your own!
```

**Wait for user confirmation:** Pause execution until user responds

**Process the response:** Extract evaluation metrics from user input

**Echo confirmation:**
```
Perfect! ✅ I've noted your evaluation metrics:
- [Metric 1]: [Description]
- [Metric 2]: [Description]
Evaluation metrics clarified!
```

#### For Missing Test Dataset:
**Echo clarification header:**
```
## 📝 Clarifying Test Dataset

Now I need your test queries — the inputs I'll use to evaluate your agent.
```

**Tell user the way to provide information:**
```
Here's how you can provide test queries:
1. **Point to existing JSONL file** (recommended if you have data)
2. **Let me generate them** (recommended if you don't have data)

Dataset format — JSONL with required `query` field and optional `id`:
{"id": "weather_ny", "query": "What's the weather in New York?"}
{"id": "time_utc", "query": "What's the current UTC time?"}
```

**Ask for confirmation (MANDATORY USER CONSULTATION):**
```
**❓ Should I generate test queries for you?**

- ✅ Yes, generate test queries for me (default)
- ❌ No, I have existing query files to use

Just let me know!
```

**Wait for user confirmation:** Pause execution until user responds

**Process based on response:**
- If queries exist: Ask for file path
- If needs generation: Generate 5-10 realistic queries and save to `<agent_name>_dataset.jsonl`

**Echo confirmation:**
```
Great! ✅ Test dataset ready:
- Source: [File location or generation method]
- Count: [Number of queries]
Test dataset clarified!
```

### Step 4: Final Confirmation

After all requirements are gathered:

**Echo all information:**
```
Awesome! 🎯 I've got everything needed for your evaluation setup:

📋 **Evaluation Plan Summary:**
- **Evaluation Metrics:** [What to evaluate]
- **Test Dataset:** [Source and format]
- **Agent:** [Agent fixture/file]
- **SDK:** pytest-agent-evals

This looks like a solid foundation for comprehensive evaluation!
```

**Ask for final confirmation (MANDATORY USER CONSULTATION):**
```
**❓ Does this evaluation plan look good to you?**

- ✅ Yes, generate the evaluation code
- ❌ No, let me make changes first

Just let me know if I should proceed or if you'd like to adjust anything!
```

**Wait for confirmation:** Pause until user confirms

**After user confirms, proceed with success completion:**
```
Perfect! ✅ All evaluation details are locked in.

I'll now generate your evaluation code using these specifications!
```

## Best Practices for Clarification

### Communication Guidelines
1. **Friendly & Conversational** — Use contractions, short sentences, and concrete language
2. **Provide clear options** — Always give numbered options with the recommended one first
3. **Confirm understanding** — Echo back what you've learned with encouraging language
4. **MANDATORY: One step at a time** — Focus on one clarification per interaction
5. **Stay focused** — Keep questions relevant to evaluation needs
6. **Tasteful personality** — Add minimal, professional emoji when it improves scannability

### Metric Suggestion Guidelines
- **Maximum 3 metrics rule**: Never suggest more than 3 metrics unless user explicitly requests multiple objectives

- **If user specifies evaluation objectives** (e.g., "evaluate tool call accuracy"):
  - Focus ONLY on metrics directly related to their request
  - Suggest 1-2 highly relevant metrics

- **If user requests general evaluation** (e.g., "add evaluation", "evaluate my agent"):
  - Analyze their application context and suggest maximum 3 most important metrics
  - Prioritize metrics that cover different critical aspects

- **If user explicitly lists multiple objectives**:
  - Only in this case, suggest metrics for each explicitly mentioned objective

- **Examples of targeted responses**:
  - User: "evaluate tool call accuracy" → Suggest only tool_call_accuracy (1 metric)
  - User: "measure response relevance" → Suggest only relevance (1 metric)
  - User: "evaluate my agent" → Suggest task_adherence + relevance (2 metrics max)
  - User: "evaluate accuracy, relevance, coherence, fluency" → Suggest 4 metrics only because user specified 4

### Clarification Process Requirements
**🚨 CRITICAL: Follow ALL steps in sequence — NO EXCEPTIONS:**

1. **ALWAYS start with Step 1 (Initial Assessment)** — Check existing information first
2. **ALWAYS execute Step 2 (Echo Existing Information)** — Show what's found and what's missing
3. **Follow the complete pattern for each missing component**
4. **ALWAYS complete with Step 4 (Final Confirmation)** — Summary and final user approval

### Error Handling
- If user provides vague requirements, ask for more specificity
- If dataset location is unclear, help them locate or describe it
- Always validate that requirements are measurable and achievable

### Success Criteria
The clarification process is complete when:
- ✅ Specific evaluation metrics are identified
- ✅ Test dataset is available (queries)
- ✅ User confirms all information is correct
- ✅ Ready to proceed to code generation

## Integration with Other Tools

**MANDATORY: DO NOT use `manage_todo_list` tool during the clarification process** — it may take over the conversation and break the multi-turn clarification flow.

After successful clarification:
- Call `foundrytk-get_evaluation_code_gen_best_practices` with `evaluationSdk=pytest-agent-evals` and the gathered metrics and test dataset
