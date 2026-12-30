import assert from "node:assert/strict";
import { reviewWarning } from "../src/lib/review-warning";

for (const text of ["Copy-Item " + "x".repeat(450) + " -Force", "(-Force) com Copy-Item", "Copy-Item -Force", "Use \x60Copy-Item\x60 com \x60-Force\x60", "copy-item $a $b -force"])
  assert.match(reviewWarning(text), /não impede sobrescrita/);
for (const text of ["Copy-Item -Path $a -Destination $b", "Get-ChildItem -Force", "Copy-Item -Forceful"])
  assert.equal(reviewWarning(text), "");
console.log("OK revisão de sobrescrita");
