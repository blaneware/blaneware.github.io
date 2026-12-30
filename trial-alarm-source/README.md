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

A person can enter an email for an item. The server stores only the email, item name, and charge date, plus confirmation and unsubscribe tokens. A confirmation email must be opened before any reminder is sent. Reminders go out 3 days and 1 day before the charge. Every email has an unsubscribe link.

Email sends through Brevo when `BREVO_API_KEY` and `REMINDER_FROM_EMAIL` are set. Resend works instead when `RESEND_API_KEY` and `REMINDER_FROM_EMAIL` are set. Resend requires a verified domain.

App alerts are optional web push notifications from the installed app. The server creates its own VAPID keys and stores them in the app database. The same scheduled job sends due email and push alerts. On iPhone and iPad, alerts work only after the site is added to the Home Screen (iOS 16.4 or later).

A GitHub Actions schedule on `blaneware/blaneware.github.io` asks the published app to send due reminders. The app also checks while it is running.

## Checks

```bash
npm test
npm run build
```
