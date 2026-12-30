import { createHmac, timingSafeEqual } from "node:crypto";

export function smsReady(): boolean {
  return Boolean(
    process.env.TWILIO_ACCOUNT_SID?.trim() &&
      process.env.TWILIO_AUTH_TOKEN?.trim() &&
      process.env.TWILIO_FROM_NUMBER?.trim(),
  );
}

export function cleanPhone(value: unknown): string | null {
  if (typeof value !== "string") return null;
  const digits = value.replace(/[^\d+]/g, "");
  const national = digits.startsWith("+1") ? digits.slice(2) : digits.startsWith("1") && digits.length === 11 ? digits.slice(1) : digits;
  if (!/^\d{10}$/.test(national)) return null;
  return `+1${national}`;
}

export async function sendSms(to: string, body: string): Promise<void> {
  if (!smsReady()) throw new Error("Text reminders are switched off");
  const sid = process.env.TWILIO_ACCOUNT_SID!.trim();
  const token = process.env.TWILIO_AUTH_TOKEN!.trim();
  const from = process.env.TWILIO_FROM_NUMBER!.trim();
  const response = await fetch(`https://api.twilio.com/2010-04-01/Accounts/${sid}/Messages.json`, {
    method: "POST",
    headers: {
      authorization: `Basic ${Buffer.from(`${sid}:${token}`).toString("base64")}`,
      "content-type": "application/x-www-form-urlencoded",
    },
    body: new URLSearchParams({ To: to, From: from, Body: body }),
  });
  if (!response.ok) throw new Error(`Twilio send failed (${response.status})`);
}

export function twilioSignatureValid(url: string, params: Record<string, string>, signature: string): boolean {
  const token = process.env.TWILIO_AUTH_TOKEN?.trim() ?? "";
  if (!token || !signature) return false;
  const data = Object.keys(params)
    .sort()
    .reduce((sum, key) => sum + key + params[key], url);
  const expected = createHmac("sha1", token).update(data).digest("base64");
  const left = Buffer.from(expected);
  const right = Buffer.from(signature);
  return left.length === right.length && timingSafeEqual(left, right);
}
