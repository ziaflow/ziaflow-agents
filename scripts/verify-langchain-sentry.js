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
  console.error("Missing SENTRY_DSN");
  process.exit(1);
}

Sentry.init({
  dsn,
  tracesSampleRate: 1.0,
  sendDefaultPii: false,
  environment: process.env.NODE_ENV || "development",
  release: process.env.SENTRY_RELEASE || "ziaflow-agents@1.0.0",
});

async function main() {
  console.log("Running LangChain Sentry AI Agent Monitoring...");

  // Synthetic user
  Sentry.setUser({ id: "ziaflow_worker_node" });

  const conversationId = `conv_ziaflow_${Date.now()}`;

  await Sentry.startSpan(
    {
      name: "AI Agent: Ziaflow Coordinator",
      op: "gen_ai.agent",
      attributes: {
        "gen_ai.conversation.id": conversationId,
        "gen_ai.agent.name": "coordinator",
        "gen_ai.system": "langchain",
        "gen_ai.request.model": "gemini-3.8-flash",
      },
    },
    async (agentSpan) => {
      console.log(`Agent active with conversation ID: ${conversationId}`);

      await Sentry.startSpan(
        {
          name: "LLM Chat: Model Invocation",
          op: "gen_ai.chat",
          attributes: {
            "gen_ai.conversation.id": conversationId,
            "gen_ai.agent.name": "coordinator",
            "gen_ai.system": "langchain",
            "gen_ai.request.model": "gemini-3.8-flash",
            "gen_ai.usage.input_tokens": 128,
            "gen_ai.usage.output_tokens": 42,
            "gen_ai.usage.total_tokens": 170,
          },
        },
        async (chatSpan) => {
          console.log("Recorded gen_ai.chat span with tokens and model metadata.");
        }
      );
    }
  );

  console.log("Flushing Sentry transport...");
  const flushed = await Sentry.flush(3000);
  console.log(`✓ Flushed to Sentry: ${flushed}`);
}

main().catch(console.error);
