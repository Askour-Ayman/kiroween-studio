import test from "node:test";
import assert from "node:assert/strict";
import { QR_MAX_BYTES, checkQrCapacity, generateQrMatrix, qrRuns } from "./qr";

test("checkQrCapacity enforces 271 UTF-8 byte ceiling", () => {
  assert.equal(checkQrCapacity("https://kiroween.example.com/rsvp?guest=elena").fits, true);
  assert.equal(checkQrCapacity("   ").fits, false);
  assert.equal(checkQrCapacity("a".repeat(QR_MAX_BYTES + 1)).fits, false);
});

test("generateQrMatrix outputs valid finder patterns and dark module", () => {
  assert.equal(generateQrMatrix(""), null);
  const m = generateQrMatrix("https://kiroween.example.com/rsvp");
  assert.ok(m && m.length >= 21);
  assert.equal(m[3][3], true);
  assert.equal(m[1][1], false);
  assert.equal(m[m.length - 8][8], true);
  const darkCount = m.flat().filter(Boolean).length;
  assert.equal(qrRuns(m).reduce((s, [, , len]) => s + len, 0), darkCount);
});
