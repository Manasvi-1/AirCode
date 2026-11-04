/**
 * AirCode Desk — Continue config helper (TypeScript mirror of config.json).
 * MIT License — config example only.
 *
 * NEVER enable anonymous telemetry. NEVER point apiBase at cloud vendors.
 */

export const AIRCODE_DESK_CONTINUE = {
  ALLOW_ANONYMOUS_TELEMETRY: false as const,
  models: [
    {
      title: "AirCode Coder (local)",
      provider: "openai",
      model: "qwen2.5-coder:14b",
      apiBase: "http://127.0.0.1:8080/v1",
      apiKey: "dev-token-change-me",
    },
  ],
  tabAutocompleteModel: {
    title: "AirCode Completions",
    provider: "openai",
    model: "qwen2.5-coder:14b",
    apiBase: "http://127.0.0.1:8080/v1",
    apiKey: "dev-token-change-me",
  },
  embeddingsProvider: {
    provider: "openai",
    model: "nomic-embed-text",
    apiBase: "http://127.0.0.1:8080/v1",
    apiKey: "dev-token-change-me",
  },
};

/** Hosts that must not appear in Desk configs on customer images. */
export const PHONE_HOME_DENYLIST = [
  "api.openai.com",
  "api.anthropic.com",
  "telemetry.continue.dev",
  "control.cursor.sh",
  "api2.cursor.sh",
  "marketplace.visualstudio.com",
  "huggingface.co",
] as const;
