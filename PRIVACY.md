# Privacy Policy

Micro-Brand Passport is designed as an open-source local development project. By default, it does not require accounts, cookies, analytics scripts, or external tracking.

## Data Processed Locally

The `/api/v1/incubate` endpoint processes the following user-provided fields:

- Brand name
- Product category
- Selling points
- Target countries

These inputs are held in memory only during request handling and optional in-memory cache storage. The default cache is temporary and is cleared when the application process stops.

## LLM Mode

LLM calls are disabled by default.

If `ENABLE_LLM=true`, request content may be sent to the configured OpenAI-compatible LLM provider. Do not submit personal data, confidential company data, customer records, private financial information, or trade secrets unless you have reviewed the provider's privacy and retention terms.

## Logs

The application logs request metadata such as method, path, status code, duration, and request ID. It does not intentionally log request bodies or API keys.

## Demo Data

The bundled market dataset is synthetic/demo calibration data for product demonstration and software testing. It is not derived from private company data or personal data.
