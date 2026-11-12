import * as Sentry from "@sentry/node";
import { HumanMessage, SystemMessage, AIMessage } from "@langchain/core/messages";

try {
  process.loadEnvFile?.();
} catch {}

const dsn =
  process.env.SENTRY_DSN_AGENT_MONITORING ||
  process.env.SENTRY_DSN_AGENTS ||
  process.env.SENTRY_DSN;

if (!dsn) {
  console.error("Missing SENTRY_DSN in environment.");
  process.exit(1);
}

// Initialize Sentry with GenAI Span support
Sentry.init({
  dsn,
  tracesSampleRate: 1.0,
  sendDefaultPii: false,
  environment: process.env.NODE_ENV || "development",
  release: process.env.SENTRY_RELEASE || "ziaflow-agents@1.0.0",
});

async function main() {
  console.log("=== ZiaFlow Fleet Observability: Sentry + LangSmith Verification ===");
  console.log(`LangSmith Tracing: ${process.env.LANGSMITH_TRACING || "disabled"}`);
  console.log(`LangSmith Project: ${process.env.LANGSMITH_PROJECT || "not set"}`);

  // Set synthetic user
  Sentry.setUser({ id: "ziaflow_worker_node" });

  const profiles = ["coordinator", "web-engineer", "analytics-monitor"];
  const selectedProfile = process.argv[2] || "coordinator";
  const conversationId = `conv_${selectedProfile}_${Date.now()}`;

  await Sentry.startSpan(
    {
      name: `AI Agent: ${selectedProfile}`,
      op: "gen_ai.agent",
      attributes: {
        "gen_ai.conversation.id": conversationId,
        "gen_ai.agent.name": selectedProfile,
        "gen_ai.system": "langchain",
        "gen_ai.request.model": "gemini-3.8-flash",
      },
    },
    async (agentSpan) => {
      console.log(`[✓] Root Agent Span active for @${selectedProfile} (${conversationId})`);

      // 1. Emulate Model Invocation Span
      await Sentry.startSpan(
        {
          name: `LLM Chat: Model Invocation`,
          op: "gen_ai.chat",
          attributes: {
            "gen_ai.conversation.id": conversationId,
            "gen_ai.agent.name": selectedProfile,
            "gen_ai.system": "langchain",
            "gen_ai.request.model": "gemini-3.8-flash",
            "gen_ai.usage.input_tokens": 142,
            "gen_ai.usage.output_tokens": 58,
            "gen_ai.usage.total_tokens": 200,
          },
        },
        async (chatSpan) => {
          console.log(`[✓] Emulated LLM invocation: 200 tokens via gemini-3.8-flash`);
        }
      );

      // 2. Emulate Tool Invocation Span
      await Sentry.startSpan(
        {
          name: `Tool Execution: status_check`,
          op: "gen_ai.tool",
          attributes: {
            "gen_ai.conversation.id": conversationId,
            "gen_ai.agent.name": selectedProfile,
            "gen_ai.tool.name": "terminal_exec",
            "gen_ai.tool.call_id": `tool_call_${Date.now()}`,
          },
        },
        async (toolSpan) => {
          console.log(`[✓] Emulated Tool call span: terminal_exec`);
        }
      );
    }
  );

  console.log("Flushing telemetry events to Sentry...");
  const flushed = await Sentry.flush(3000);
  console.log(`[✓] Telemetry flushed to Sentry: ${flushed}`);
}

main().catch(console.error);
