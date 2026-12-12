import assert from "node:assert/strict";
import test from "node:test";
import { findWorkshops } from "../lib/workshops.ts";

test("all sessions are unique and in weekend order", () => {
  const all = findWorkshops();
  assert.equal(all.length, 6);
  assert.equal(new Set(all.map(x => x.id)).size, all.length);
  assert.deepEqual(all.map(x => x.day), [...Array(3).fill("Saturday"), ...Array(3).fill("Sunday")]);
});

test("terms can match across fields and ignore case and whitespace", () => {
  const result = findWorkshops({query: "  LEAVES   botanical  "});
  assert.deepEqual(result.map(x => x.id), ["impressions"]);
  assert.equal(findWorkshops({query: "  "}).length, 6);
});

test("day, topic and text must all match", () => {
  assert.deepEqual(findWorkshops({day: "Sunday", topic: "Clay", query: "tile"}).map(x => x.id), ["tiles"]);
  assert.deepEqual(findWorkshops({day: "Saturday", topic: "Clay", query: "tile"}), []);
});
