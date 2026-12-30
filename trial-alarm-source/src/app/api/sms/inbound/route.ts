import { sql } from "../../../../lib/db";
import { cleanPhone, smsReady, twilioSignatureValid } from "../../../../lib/sms";

function twiml(message: string): Response {
  const xml = `<?xml version="1.0" encoding="UTF-8"?><Response><Message>${message}</Message></Response>`;
  return new Response(xml, { status: 200, headers: { "content-type": "text/xml; charset=utf-8" } });
}

export async function POST(request: Request) {
  if (!smsReady()) return new Response("Text reminders are off.", { status: 503 });
  const form = await request.formData();
  const params: Record<string, string> = {};
  for (const [key, value] of form.entries()) {
    if (typeof value === "string") params[key] = value;
  }
  const signature = request.headers.get("x-twilio-signature") ?? "";
  const url = "https://trial-alarm.apps.grok.bot/api/sms/inbound";
  if (!twilioSignatureValid(url, params, signature)) {
    return new Response("Invalid signature.", { status: 403 });
  }
  const phone = cleanPhone(params.From ?? "");
  const body = (params.Body ?? "").trim().toUpperCase();
  if (!phone) return twiml("Trial Alarm could not read that number.");

  if (["STOP", "STOPALL", "UNSUBSCRIBE", "CANCEL", "END", "QUIT"].includes(body)) {
    await sql(
      "update reminder_optins set sms_stopped_at = now() where phone = $1 and sms_stopped_at is null",
      [phone],
    );
    return twiml("You are unsubscribed from Trial Alarm texts. No more texts will be sent. Reply START to opt in again.");
  }
  if (["HELP", "INFO"].includes(body)) {
    return twiml("Trial Alarm sends charge reminders you asked for. Msg and data rates may apply. Reply STOP to cancel. https://blaneware.github.io/trial-alarm/");
  }
  if (["START", "YES", "UNSTOP"].includes(body)) {
    const updated = await sql<{ id: string }>(
      `update reminder_optins
       set sms_stopped_at = null
       where phone = $1 and sms_opt_in_at is not null and confirmed_at is not null and unsubscribed_at is null
       returning id`,
      [phone],
    );
    if (updated.length === 0) {
      return twiml("No text reminder is on for this number. Opt in on Trial Alarm first.");
    }
    return twiml("Trial Alarm texts are on again. Reply STOP to cancel, HELP for help.");
  }
  return twiml("Trial Alarm: reply HELP for help or STOP to cancel texts.");
}
