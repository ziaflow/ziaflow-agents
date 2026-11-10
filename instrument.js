import * as Sentry from "@sentry/astro";

try {
  process.loadEnvFile?.();
} catch {}

const dsn =
  process.env.SENTRY_DSN_AGENT_MONITORING ||
  process.env.SENTRY_DSN ||
  "https://8a006f2b35c7a9d7b94273826e7f563c@o4512386585591808.ingest.us.sentry.io/4512386802515968";

Sentry.init({
  dsn,
  // Tracing must be enabled for agent monitoring to work
  tracesSampleRate: 1.0,
  environment: process.env.NODE_ENV || "development",
  release: process.env.SENTRY_RELEASE || "ziaflow-agents@1.0.0",
});

export default Sentry;
