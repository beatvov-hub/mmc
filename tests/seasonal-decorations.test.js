const assert = require("node:assert/strict");
const test = require("node:test");
const { events, isActive, previewMode } = require("../scripts/seasonal-decorations.js");

test("Autumn decorations follow Japan midnight boundaries, including for overseas visitors", () => {
  const event = events.autumn2026;
  assert.equal(isActive(event, Date.parse("2026-10-30T14:59:59Z")), false);
  assert.equal(isActive(event, Date.parse("2026-10-30T15:00:00Z")), true);
  assert.equal(isActive(event, Date.parse("2026-11-30T14:59:59Z")), true);
  assert.equal(isActive(event, Date.parse("2026-11-30T15:00:00Z")), false);
});

test("preview overrides are confined to local development hosts", () => {
  const location = (hostname, search) => ({ hostname, search });
  assert.equal(previewMode(location("localhost", "?mmcSeason=autumn")), "autumn");
  assert.equal(previewMode(location("127.0.0.1", "?mmcSeason=reduced")), "reduced");
  assert.equal(previewMode(location("localhost", "?mmcSeason=off")), "off");
  assert.equal(previewMode(location("mainichi-miru.com", "?mmcSeason=autumn")), null);
  assert.equal(previewMode(location("localhost", "?mmcSeason=unknown")), null);
});


test("Christmas starts and ends at midnight Japan time", () => {
  const event = events.christmas2026;
  assert.equal(isActive(event, Date.parse("2026-11-30T14:59:59Z")), false);
  assert.equal(isActive(event, Date.parse("2026-11-30T15:00:00Z")), true);
  assert.equal(isActive(event, Date.parse("2026-12-25T14:59:59Z")), true);
  assert.equal(isActive(event, Date.parse("2026-12-25T15:00:00Z")), false);
  assert.equal(previewMode({hostname:"localhost", search:"?mmcSeason=christmas"}), "christmas");
});
