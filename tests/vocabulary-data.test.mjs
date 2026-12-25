import assert from "node:assert/strict";
import { readFile } from "node:fs/promises";
import test from "node:test";

const requiredLanguages = ["kk", "en", "tk", "prs", "ps", "be", "hu", "ky", "zh-CN", "mn", "ur", "ru", "tr", "uz", "uk"];

test("bundles 300 unique daily vocabulary entries in every interface language", async () => {
  const raw = await readFile(new URL("../app/data/daily-vocabulary.json", import.meta.url), "utf8");
  const entries = JSON.parse(raw);

  assert.equal(entries.length, 300);
  assert.equal(new Set(entries.map((entry) => entry.kazakh.toLocaleLowerCase("kk"))).size, 300);
  assert.equal(new Set(entries.map((entry) => entry.category)).size, 10);
  for (const [index, entry] of entries.entries()) {
    assert.equal(entry.id, index + 1);
    assert.deepEqual(Object.keys(entry.translations).sort(), [...requiredLanguages].sort());
    assert.ok(Object.values(entry.translations).every((translation) => typeof translation === "string" && translation.trim().length > 0));
    assert.equal(entry.translations.kk, entry.kazakh);
  }
});

test("does not contain known machine-translation hallucinations", async () => {
  const raw = await readFile(new URL("../app/data/daily-vocabulary.json", import.meta.url), "utf8");
  const entries = JSON.parse(raw);
  const translations = entries.flatMap((entry) => Object.values(entry.translations));
  const forbidden = /Sheryl Crow|Sherlock Holmes|Sylvester Stallone|São Paulo|Telugu|Al\s*-\s*Qa|Shopify|Suzuki/i;

  assert.ok(translations.every((translation) => !forbidden.test(translation)));
});

test("keeps reviewed meanings for ambiguous daily-action words", async () => {
  const raw = await readFile(new URL("../app/data/daily-vocabulary.json", import.meta.url), "utf8");
  const entries = JSON.parse(raw);
  const byKazakh = new Map(entries.map((entry) => [entry.kazakh, entry.translations]));

  assert.deepEqual(
    ["en", "ru", "tr", "uz", "ky"].map((language) => byKazakh.get("айту")[language]),
    ["to say", "говорить", "söylemek", "aytmoq", "айтуу"],
  );
  assert.deepEqual(
    ["en", "ru", "tr", "uz", "ky"].map((language) => byKazakh.get("сұрау")[language]),
    ["to ask", "спрашивать", "sormak", "so'ramoq", "суроо"],
  );
  assert.deepEqual(
    ["en", "ru", "tr", "uz", "ky"].map((language) => byKazakh.get("ашу")[language]),
    ["to open", "открывать", "açmak", "ochmoq", "ачуу"],
  );
  assert.deepEqual(
    ["en", "ru", "tr", "uz", "ky"].map((language) => byKazakh.get("бастау")[language]),
    ["to start", "начинать", "başlamak", "boshlamoq", "баштоо"],
  );
});

test("bundles complete interface copy for every language", async () => {
  const raw = await readFile(new URL("../app/data/ui-copy.json", import.meta.url), "utf8");
  const copy = JSON.parse(raw);
  assert.deepEqual(Object.keys(copy).sort(), [...requiredLanguages].sort());
  const requiredKeys = Object.keys(copy.kk).sort();
  assert.ok(requiredKeys.length >= 35);
  for (const languageCopy of Object.values(copy)) {
    assert.deepEqual(Object.keys(languageCopy).sort(), requiredKeys);
    assert.ok(Object.values(languageCopy).every((value) => typeof value === "string" && value.trim().length > 0));
  }
});
