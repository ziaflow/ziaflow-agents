import * as Sentry from "@sentry/node";

try {
  process.loadEnvFile?.();
} catch {}

Sentry.init({
  dsn: process.env.SENTRY_DSN_AGENTS || process.env.SENTRY_DSN || "https://984194c0fce981f464acc1ee902ba3d5@o4512386585591808.ingest.us.sentry.io/4512387753181184",
  // Tracing sample rate (1.0 = 100% of transactions)
  tracesSampleRate: 1.0,
  environment: process.env.NODE_ENV || "development",
  release: process.env.SENTRY_RELEASE || "ziaflow-agents@1.0.0",
});

export default Sentry;
