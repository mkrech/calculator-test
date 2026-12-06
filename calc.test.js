import { test } from "node:test";
import assert from "node:assert/strict";
import { add, cube } from "./calc.js";

test("add", () => assert.equal(add(2, 3), 5));

test("cube", () => {
  assert.equal(cube(2), 8);
  assert.equal(cube(-3), -27);
  assert.equal(cube(0), 0);
});
