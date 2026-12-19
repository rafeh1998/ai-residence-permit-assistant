import test from "node:test";
import assert from "node:assert/strict";

import { mockNextStep } from "../mockApi.js";

const FULL_ANSWERS = {
  full_name: "Ada Lovelace",
  city: "Berlin",
  study_change_flag: false,
  blocked_account_ok: true,
};

test("empty answers return the full_name question first", async () => {
  const result = await mockNextStep("session-1", {});

  assert.equal(result.next_question.id, "full_name");
  assert.equal(result.next_question.text, "What is your full name?");
  assert.equal(result.is_complete, false);
  assert.equal(result.confidence_warning, false);
  assert.equal(result.warning_message, null);
});

test("after answering the first two questions the next one is study_change_flag", async () => {
  const result = await mockNextStep("session-1", {
    full_name: "Ada Lovelace",
    city: "Berlin",
  });

  assert.equal(result.next_question.id, "study_change_flag");
  assert.equal(result.is_complete, false);
});

test("all answers make the flow complete with no next question", async () => {
  const result = await mockNextStep("session-1", FULL_ANSWERS);

  assert.equal(result.is_complete, true);
  assert.equal(result.next_question, null);
  assert.equal(typeof result.download_url, "string");
});

test("clean answers produce no confidence warning", async () => {
  const result = await mockNextStep("session-1", FULL_ANSWERS);

  assert.equal(result.confidence_warning, false);
  assert.equal(result.warning_message, null);
});

test("study program change raises a confidence warning", async () => {
  const result = await mockNextStep("session-1", {
    ...FULL_ANSWERS,
    study_change_flag: true,
  });

  assert.equal(result.confidence_warning, true);
  assert.notEqual(result.warning_message, null);
  assert.equal(typeof result.warning_message, "string");
});

test("missing blocked account proof raises a confidence warning", async () => {
  const result = await mockNextStep("session-1", {
    ...FULL_ANSWERS,
    blocked_account_ok: false,
  });

  assert.equal(result.confidence_warning, true);
  assert.notEqual(result.warning_message, null);
});
