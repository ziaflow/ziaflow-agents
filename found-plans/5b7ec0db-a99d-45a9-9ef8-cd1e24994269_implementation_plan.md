# SEO Agent Improvement Plan

## Goal Description

Test the existing SEO agent, improve its capabilities, and expand into a Multi-Agent Architecture to handle SEO, Analytics, CRO, and Web Development tasks.

## User Review Required

> [!IMPORTANT]
> Mastra UI currently supports only one agent. I will disable the check in `src/mastra/index.ts` to allow multiple agents, but the UI might behave unexpectedly.
> I will create a "Manager Agent" that acts as the primary interface and delegates to others.

## Proposed Changes

### src/mastra/agents

#### [NEW] [managerAgent.ts](file:///c:/Users/jerem/seo-agent-export/src/mastra/agents/managerAgent.ts)

- The orchestrator agent.
- Instructions: "You are the Manager. Delegate tasks to specialists."
- Tools: `delegateTool`.

#### [NEW] [analyticsAgent.ts](file:///c:/Users/jerem/seo-agent-export/src/mastra/agents/analyticsAgent.ts)

- Specialized in analyzing data.
- Tools: `googleAnalyticsTool`, `microsoftClarityTool`.

#### [NEW] [croAgent.ts](file:///c:/Users/jerem/seo-agent-export/src/mastra/agents/croAgent.ts)

- Specialized in CRO.
- Tools: `microsoftClarityTool`, `contentGenerationTool`.

#### [NEW] [webDevAgent.ts](file:///c:/Users/jerem/seo-agent-export/src/mastra/agents/webDevAgent.ts)

- Specialized in code.
- Tools: `githubTool`, `playwrightTool`.

### src/mastra

#### [MODIFY] [index.ts](file:///c:/Users/jerem/seo-agent-export/src/mastra/index.ts)

- Register all new agents.
- **Remove/Comment out** the single-agent check.

### src/mastra/tools

#### [NEW] [delegateTool.ts](file:///c:/Users/jerem/seo-agent-export/src/mastra/tools/delegateTool.ts)

- A tool that allows the Manager to call other agents.
- Input: `agentName`, `message`.
- Output: Agent's response.

## Verification Plan

# SEO Agent Improvement Plan

## Goal Description

Test the existing SEO agent, improve its capabilities, and expand into a Multi-Agent Architecture to handle SEO, Analytics, CRO, and Web Development tasks.

## User Review Required

> [!IMPORTANT]
> Mastra UI currently supports only one agent. I will disable the check in `src/mastra/index.ts` to allow multiple agents, but the UI might behave unexpectedly.
> I will create a "Manager Agent" that acts as the primary interface and delegates to others.

## Proposed Changes

### src/mastra/agents

#### [NEW] [managerAgent.ts](file:///c:/Users/jerem/seo-agent-export/src/mastra/agents/managerAgent.ts)

- The orchestrator agent.
- Instructions: "You are the Manager. Delegate tasks to specialists."
- Tools: `delegateTool`.

#### [NEW] [analyticsAgent.ts](file:///c:/Users/jerem/seo-agent-export/src/mastra/agents/analyticsAgent.ts)

- Specialized in analyzing data.
- Tools: `googleAnalyticsTool`, `microsoftClarityTool`.

#### [NEW] [croAgent.ts](file:///c:/Users/jerem/seo-agent-export/src/mastra/agents/croAgent.ts)

- Specialized in CRO.
- Tools: `microsoftClarityTool`, `contentGenerationTool`.

#### [NEW] [webDevAgent.ts](file:///c:/Users/jerem/seo-agent-export/src/mastra/agents/webDevAgent.ts)

- Specialized in code.
- Tools: `githubTool`, `playwrightTool`.

### src/mastra

#### [MODIFY] [index.ts](file:///c:/Users/jerem/seo-agent-export/src/mastra/index.ts)

- Register all new agents.
- **Remove/Comment out** the single-agent check.

### src/mastra/tools

#### [NEW] [delegateTool.ts](file:///c:/Users/jerem/seo-agent-export/src/mastra/tools/delegateTool.ts)

- A tool that allows the Manager to call other agents.
- Input: `agentName`, `message`.
- Output: Agent's response.

## Verification Plan

### Automated Tests

- Create `scripts/test-multi-agent.ts` to simulate a request like "Analyze site traffic and suggest CRO improvements."
- Verify that `managerAgent` calls `analyticsAgent` and `croAgent`.

### Manual Verification

- [x] Run the test script and observe the logs for delegation.
- [x] Verified that `managerAgent` successfully communicates with the LLM and delegates tasks.
