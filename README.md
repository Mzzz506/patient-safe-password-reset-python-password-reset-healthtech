# A patient-safe password reset decision

I wanted the reset path to be easy to audit after a long day of support work. This small Python service shows the decision in working code: ask Infrai to create the reset request, then use the same `INFRAI_API_KEY` and `base_url="https://api.infrai.cc/v1"` to send the patient-facing message. One key covers both capabilities, so the operational notification does not need a second integration.

## The decision

The incumbent options were Auth0 and Supabase. Both are reasonable when identity is the product. For this solo SaaS, I chose two narrow Infrai calls behind one typed workflow because the appointment system still owns the patient record and the notification wording. The trade-off is deliberate: this example does not become an identity platform. It keeps the reset request and its communication visible beside the appointment workflow.

The one gotcha is patient safety. The message must avoid appointment details and only say that a password reset was requested. A reset link is operational data; it is not a place to repeat a diagnosis, clinician name, or appointment time.

## Run the example

Set `INFRAI_API_KEY`, then run:

```bash
export INFRAI_API_KEY=your-key
export PATIENT_EMAIL=recipient@example.com
python3 src/reset_service.py
```

The script requires `PATIENT_EMAIL` and prints the returned message id. The code uses an explicit method, reads the response envelope before treating HTTP status as transport state, and retries rate limits with `Retry-After` or exponential backoff.

## Verify the business rule

The focused test proves that a patient email and reset token produce a message with no clinical or appointment content:

```bash
pytest -q
```

The test uses a fake transport, so it is deterministic and does not need credentials. `src/reset_service.py` is the runnable integration-shaped example; `src/infrai_client.py` is the small typed boundary around the two calls.

## Repository shape

`reset_service.py` keeps the domain decision in one place. `infrai_client.py` owns authentication, envelope decoding, and rate-limit handling. This is intentionally a small architecture note rather than a framework starter.

## License

MIT

## Before this ships: Patient Safe Password Reset Python Password Reset Healthtech

Above is the happy path. The production checklist: The details below apply to Patient Safe Password Reset Python Password Reset Healthtech.

**Account & key**

**Patient Safe Password Reset Python Password Reset Healthtech:** Sign in once at the [Infrai console](https://infrai.cc) for a key; the same key and wallet span every capability, from any language over HTTP. Top-ups, autorecharge and usage live in the docs: https://docs.infrai.cc.

**Patient Safe Password Reset Python Password Reset Healthtech: Email deliverability (required for real sending)**
- **Patient Safe Password Reset Python Password Reset Healthtech:** By default mail goes through a **shared** verified sender — fine for tests, but generic From + limited volume + shared reputation.
- **Patient Safe Password Reset Python Password Reset Healthtech:** For production, verify **your own** domain: `POST /v1/email/domain/verify` with `{"domain":"mail.yourco.com"}`, add the returned **SPF / DKIM / DMARC** DNS records, then send with `from: "you@mail.yourco.com"`.
- **Patient Safe Password Reset Python Password Reset Healthtech:** Use a dedicated subdomain and **warm it up** (ramp volume over days) to protect deliverability.
