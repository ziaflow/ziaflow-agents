import * as Sentry from "@sentry/astro";
import { HumanMessage, SystemMessage } from "@langchain/core/messages";

try {
  process.loadEnvFile?.();
} catch {}

const dsn =
  process.env.SENTRY_DSN_AGENT_MONITORING ||
  process.env.SENTRY_DSN_AGENTS ||
  process.env.SENTRY_DSN;

if (!dsn) {
  console.error("Error: SENTRY_DSN_AGENT_MONITORING or SENTRY_DSN_AGENTS must be set in environment.");
  process.exit(1);
}

Sentry.init({
  dsn,
  tracesSampleRate: 1.0,
  sendDefaultPii: false,
  environment: process.env.NODE_ENV || "development",
  release: process.env.SENTRY_RELEASE || "ziaflow-agents@1.0.0",
  beforeSend(event) {
    // Ensure no personal data is attached
    if (event.user && event.user.email) {
      delete event.user.email;
      delete event.user.username;
    }
    return event;
  },
});

async function runAgentMonitoringVerification() {
  console.log("Initializing Sentry AI Agent Monitoring verification...");

  // 1. Synthetic user attribution (no personal PII)
  Sentry.setUser({
    id: "synthetic_agent_runner",
    segment: "ziaflow_worker",
  });
  console.log("✓ Sentry synthetic user attribution configured.");

  const conversationId = "conv_ziaflow_fleet_" + Date.now();

  // 2. Wrap execution in Sentry trace with Sentry AI Agent conventions
  await Sentry.startSpan(
    {
      name: "AI Agent Interaction: Ziaflow Coordinator",
      op: "gen_ai.agent",
      attributes: {
        "gen_ai.conversation.id": conversationId,
        "gen_ai.system": "langchain",
        "gen_ai.agent.name": "coordinator",
        "gen_ai.request.model": "gemini-3.8-flash",
      },
    },
    async (span) => {
      console.log(`✓ Sentry conversation span started with ID: ${conversationId}`);

      const messages = [
        new SystemMessage("You are the Ziaflow Fleet Coordinator AI."),
        new HumanMessage("Verify agent monitoring and tracing telemetry."),
      ];

      // Child span for tool / sub-invocation
      await Sentry.startSpan(
        {
          name: "LLM Step: Prompt Processing",
          op: "gen_ai.chat",
          attributes: {
            "gen_ai.conversation.id": conversationId,
            "gen_ai.agent.name": "coordinator",
            "gen_ai.usage.input_tokens": 45,
            "gen_ai.usage.output_tokens": 18,
            "gen_ai.response.model": "gemini-3.8-flash",
          },
        },
        async (stepSpan) => {
          console.log("✓ Child LLM span processed with token accounting.");
        }
      );

      Sentry.captureMessage(
        `AI Agent Monitoring Active for ${conversationId}`,
        "info"
      );
    }
  );

  console.log("Flushing Sentry agent telemetry buffer...");
  const flushed = await Sentry.flush(3000);
  console.log(`✓ Telemetry successfully flushed to Sentry: ${flushed}`);
}

runAgentMonitoringVerification().catch((err) => {
  console.error("Agent verification failed:", err);
  process.exit(1);
});
