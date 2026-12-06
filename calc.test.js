import { test } from "node:test";
import assert from "node:assert/strict";
import { add, square } from "./calc.js";

test("add", () => assert.equal(add(2, 3), 5));
test("square", () => assert.equal(square(4), 16));
