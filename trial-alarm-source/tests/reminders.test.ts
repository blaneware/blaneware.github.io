import test from "node:test";
import assert from "node:assert/strict";
import { cleanPhone, smsReady } from "../src/lib/sms.ts";
import { mailReady } from "../src/lib/mail.ts";
import { reminderSms, reminderText } from "../src/lib/reminderCopy.ts";

test("US phone numbers normalize to E.164", () => {
  assert.equal(cleanPhone("(415) 555-2671"), "+14155552671");
  assert.equal(cleanPhone("4155552671"), "+14155552671");
  assert.equal(cleanPhone("123"), null);
});

test("text and email stay off until provider secrets exist", () => {
  assert.equal(smsReady(), false);
  assert.equal(mailReady(), false);
});

test("reminder copy includes the real item and an unsubscribe link", () => {
  const text = reminderText("Spotify", "2027-01-13", 3, "https://blaneware.github.io/trial-alarm/unsubscribe/?token=abc");
  assert.match(text, /Spotify charges in 3 days/);
  assert.match(text, /unsubscribe/i);
  assert.match(reminderSms("Spotify", 1), /STOP/);
});
