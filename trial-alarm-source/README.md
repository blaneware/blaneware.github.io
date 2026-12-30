# Trial Alarm

A free, no-login tool from The Subscription Guy (@MrSubscriptions). People add a free trial, intro price, 0% APR promo, or $0 first-year card fee. The app shows the charge date, what forgetting would cost over the next 12 months, and the official cancel page.

The list stays in the browser. No bank linking. No card numbers.

The indexable site is https://blaneware.github.io/trial-alarm/. The app copy at https://trial-alarm.apps.grok.bot sends reminders and stores opt-ins. That host adds `noindex`.

## Run locally

```bash
npm install
npm test
npm run dev
```

Open http://localhost:3000.

## Static export

```bash
NEXT_PUBLIC_BASE_PATH=/trial-alarm NEXT_PUBLIC_API_BASE=https://trial-alarm.apps.grok.bot npm run export:static
```

`dist-static/` is the GitHub Pages build. It posts reminder signups back to the published app.

## Reminders

A person enters an email, and optionally a US phone number with a separate text opt-in. The server stores only the email, phone, item name, and charge date, plus confirmation and unsubscribe tokens. A confirmation email must be opened before any reminder is sent. Reminders go out 3 days and 1 day before the charge. Every email has an unsubscribe link.

Email sends through Brevo when `BREVO_API_KEY` and `REMINDER_FROM_EMAIL` are set. Resend works instead when `RESEND_API_KEY` and `REMINDER_FROM_EMAIL` are set. Resend requires a verified domain.

Texts stay off until `TWILIO_ACCOUNT_SID`, `TWILIO_AUTH_TOKEN`, and `TWILIO_FROM_NUMBER` are set. No text is sent without the opt-in box. The Twilio number webhook should be `https://trial-alarm.apps.grok.bot/api/sms/inbound` so STOP and HELP work.

A GitHub Actions schedule on `blaneware/blaneware.github.io` asks the published app to send due reminders. The app also checks while it is running.

## Checks

```bash
npm test
npm run build
```
