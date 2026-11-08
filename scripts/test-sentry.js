import "./../instrument.js";
import * as Sentry from "@sentry/node";

async function main() {
  console.log("Testing Sentry for Agents project...");
  const dsn = process.env.SENTRY_DSN_AGENTS || process.env.SENTRY_DSN;
  if (!dsn) {
    console.warn("⚠️ Warning: SENTRY_DSN_AGENTS (or SENTRY_DSN) is not set in the environment.");
    console.log("Set your DSN with: $env:SENTRY_DSN_AGENTS=\"your-dsn-url\"");
  }

  try {
    Sentry.captureMessage("ZiaFlow Agents Engine Initialized", "info");
    console.log("✓ Sentry info message queued.");

    // Trigger a captured test exception
    throw new Error("Sentry Test Error from ZiaFlow Agents project");
  } catch (err) {
    const eventId = Sentry.captureException(err);
    console.log(`✓ Test exception captured. Event ID: ${eventId}`);
  }

  // Flush buffer before process exit
  console.log("Flushing Sentry transport buffer...");
  await Sentry.flush(2000);
  console.log("✓ Done.");
}

main().catch(console.error);
