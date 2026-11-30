import * as Sentry from "@sentry/node";

try {
  process.loadEnvFile?.();
} catch {
  // Node versions without loadEnvFile will use their existing environment.
}

const dsn =
  process.env.SENTRY_DSN_AGENT_MONITORING ||
  process.env.SENTRY_DSN_AGENTS ||
  process.env.SENTRY_DSN;

if (dsn) {
  Sentry.init({
    dsn,
    tracesSampleRate: 1.0,
    sendDefaultPii: false,
    environment: process.env.NODE_ENV || "development",
    release: process.env.SENTRY_RELEASE || "ziaflow-agents@1.0.0",
    beforeSend(event) {
      // Strip user PII
      delete event.user;

      // Scrub request headers and cookies
      if (event.request) {
        delete event.request.headers;
        delete event.request.cookies;
        delete event.request.query_string;
        delete event.request.data;
      }

      // Scrub sensitive keywords from breadcrumbs
      const sensitiveKeywords = [
        "instruction",
        "prompt",
        "token",
        "password",
        "email",
        "secret",
        "payload",
        "key",
        "auth",
        "credential",
      ];
      if (event.breadcrumbs && Array.isArray(event.breadcrumbs)) {
        for (const b of event.breadcrumbs) {
          if (b.message && sensitiveKeywords.some((k) => b.message.toLowerCase().includes(k))) {
            b.message = "[SCRUBBED]";
          }
          if (b.data && typeof b.data === "object") {
            for (const key of Object.keys(b.data)) {
              if (sensitiveKeywords.some((k) => key.toLowerCase().includes(k))) {
                b.data[key] = "[SCRUBBED]";
              }
            }
          }
        }
      }

      return event;
    },
  });
}

export default Sentry;
