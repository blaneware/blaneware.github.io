import type { Metadata } from "next";
import { canonicalUrl, withBase } from "../../lib/paths";

export const metadata: Metadata = {
  alternates: { canonical: canonicalUrl("/privacy") },
};

export default function PrivacyPage() {
  return (
    <main className="wrap">
      <p className="kicker">Trial Alarm</p>
      <h1>Privacy note</h1>
      <div className="card">
        <p>Your trial list stays in this browser. There is no account and no bank linking.</p>
        <p>If you ask for a reminder, we store only the email, optional phone number, item name, and charge date. We also keep a confirmation token and an unsubscribe token so the reminder can be confirmed and stopped. We use that to send a reminder 3 days and 1 day before the charge. Every email includes an unsubscribe link. Reminders start only after you confirm the email.</p>
        <p>Text reminders are optional and stay off until you check the consent box. Message and data rates may apply. Reply STOP to cancel texts and HELP for help. We do not send texts without that opt-in.</p>
        <p>If you turn on browser phone reminders, we store the browser push subscription plus the service name, charge date, and amount label needed to send that reminder. Those reminders are optional. Calendar files stay on your phone and do not need this.</p>
        <p>Invite counts use a random code. We do not ask for card numbers, bank logins, or passwords. We do not sell data.</p>
        <p>You can export or delete your list from the app. Clearing this browser's storage removes the list from this phone.</p>
        <p><a href={withBase("/")}>Back to Trial Alarm</a></p>
      </div>
    </main>
  );
}
