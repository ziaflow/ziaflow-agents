import * as Sentry from "@sentry/node";

Sentry.init({
  dsn: process.env.SENTRY_DSN_AGENTS || process.env.SENTRY_DSN,
  // Tracing sample rate (1.0 = 100% of transactions)
  tracesSampleRate: 1.0,
  environment: process.env.NODE_ENV || "development",
  release: process.env.SENTRY_RELEASE || "ziaflow-agents@1.0.0",
});

export default Sentry;
