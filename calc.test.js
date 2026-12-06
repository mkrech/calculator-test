import { test } from "node:test";
import assert from "node:assert/strict";
import { add, negate } from "./calc.js";

test("add", () => assert.equal(add(2, 3), 5));

test("negate", () => {
  assert.equal(negate(5), -5);
  assert.equal(negate(-5), 5);
  assert.equal(negate(0), -0);
});
