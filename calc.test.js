import { test } from "node:test";
import assert from "node:assert/strict";
import { add, modulo } from "./calc.js";

test("add", () => assert.equal(add(2, 3), 5));

test("modulo", () => {
  assert.equal(modulo(7, 3), 1);
  assert.equal(modulo(-7, 3), -1);
  assert.equal(modulo(6, 3), 0);
});

test("modulo by zero throws", () => {
  assert.throws(() => modulo(1, 0), RangeError);
});
