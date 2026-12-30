import { randomUUID } from "node:crypto";
import { sql } from "../../../lib/db";
import { cleanEmail, cleanText, json, options } from "../../../lib/http";
import { mailReady, sendMail } from "../../../lib/mail";
import { confirmationText, confirmUrl, oneClickUnsubscribeUrl, unsubscribeUrl } from "../../../lib/reminderCopy";
import { cleanPhone, smsReady } from "../../../lib/sms";

export function OPTIONS() {
  return options();
}

export async function POST(request: Request) {
  const body = (await request.json().catch(() => null)) as Record<string, unknown> | null;
  const email = cleanEmail(body?.email);
  const serviceName = cleanText(body?.serviceName);
  const chargeDate = typeof body?.chargeDate === "string" ? body.chargeDate : "";
  const phone = body?.phone ? cleanPhone(body.phone) : null;
  const smsOptIn = body?.smsOptIn === true;
  if (!email || !serviceName || !/^\d{4}-\d{2}-\d{2}$/.test(chargeDate)) {
    return json({ error: "Enter an email, a service name, and a charge date." }, 400);
  }
  if (body?.phone && !phone) return json({ error: "Enter a US phone number, or leave it blank." }, 400);
  if (smsOptIn && !phone) return json({ error: "Add a phone number to get text reminders." }, 400);
  if (phone && !smsOptIn) return json({ error: "Check the text reminder box, or leave the phone number blank." }, 400);

  const recent = await sql<{ n: string }>(
    "select count(*)::text as n from reminder_optins where email = $1 and created_at > now() - interval '1 day'",
    [email],
  );
  if (Number(recent[0]?.n ?? 0) >= 20) {
    return json({ error: "That email already has several reminders saved today." }, 429);
  }

  const confirmToken = randomUUID();
  const unsubscribeToken = randomUUID();
  await sql(
    `insert into reminder_optins
      (id, email, phone, service_name, charge_date, unsubscribe_token, confirm_token, sms_opt_in_at)
     values ($1, $2, $3, $4, $5, $6, $7, $8)`,
    [
      randomUUID(),
      email,
      phone,
      serviceName,
      chargeDate,
      unsubscribeToken,
      confirmToken,
      smsOptIn ? new Date().toISOString() : null,
    ],
  );

  if (!mailReady()) {
    return json({
      ok: true,
      sending: false,
      smsReady: smsReady(),
      message: "Saved. Confirming email is not connected yet, so reminders are not sending.",
    });
  }

  try {
    await sendMail({
      to: email,
      subject: `Confirm your ${serviceName} reminder`,
      text: confirmationText(serviceName, chargeDate, confirmUrl(confirmToken), unsubscribeUrl(unsubscribeToken)),
      unsubscribeUrl: oneClickUnsubscribeUrl(unsubscribeToken),
    });
  } catch {
    return json({
      ok: true,
      sending: false,
      message: "Saved, but the confirmation email could not be sent. Try again later.",
    });
  }

  return json({
    ok: true,
    sending: true,
    message: "Check your email and confirm the reminder. Nothing is sent until you confirm.",
  });
}
