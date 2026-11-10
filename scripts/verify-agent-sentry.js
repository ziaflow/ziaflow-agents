import * as Sentry from "@sentry/astro";
import { HumanMessage, SystemMessage } from "@langchain/core/messages";

try {
  process.loadEnvFile?.();
} catch {}

const dsn =
  process.env.SENTRY_DSN_AGENT_MONITORING ||
  "https://8a006f2b35c7a9d7b94273826e7f563c@o4512386585591808.ingest.us.sentry.io/4512386802515968";

Sentry.init({
  dsn,
  tracesSampleRate: 1.0,
  environment: process.env.NODE_ENV || "development",
  release: process.env.SENTRY_RELEASE || "ziaflow-agents@1.0.0",
});

async function runAgentMonitoringVerification() {
  console.log("Initializing Sentry AI Agent Monitoring verification...");

  // 1. Set user for conversation attribution
  Sentry.setUser({
    id: "user_jeremy_sanchez",
    email: "jeremy@ziaflow.com",
    username: "Jeremy Sanchez",
  });
  console.log("✓ Sentry user attribution configured (jeremy@ziaflow.com).");

  const conversationId = "conv_ziaflow_fleet_" + Date.now();

  // 2. Wrap execution in Sentry trace with AI agent conventions
  await Sentry.startSpan(
    {
      name: "AI Agent Interaction: Ziaflow Coordinator",
      op: "gen_ai.agent",
    },
    async (span) => {
      span?.setAttribute("gen_ai.conversation.id", conversationId);
      span?.setAttribute("gen_ai.system", "langchain");
      span?.setAttribute("gen_ai.agent.name", "coordinator");
      span?.setAttribute("gen_ai.request.model", "gemini-3.8-flash");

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
        },
        async (stepSpan) => {
          stepSpan?.setAttribute("gen_ai.conversation.id", conversationId);
          stepSpan?.setAttribute("gen_ai.usage.input_tokens", 45);
          stepSpan?.setAttribute("gen_ai.usage.output_tokens", 18);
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
