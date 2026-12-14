const test = require('node:test');
const assert = require('node:assert/strict');
const vm = require('node:vm');
const fs = require('node:fs');
function relay() {
  const properties = new Map([['VISITOR_RELAY_SECRET', 'x'.repeat(40)], ['PECO_ADDRESS', 'peco@example.test']]);
  const sent = [];
  const context = {
    PropertiesService: { getScriptProperties: () => ({ getProperty: k => properties.get(k), setProperty: (k,v) => properties.set(k,v) }) },
    LockService: { getScriptLock: () => ({ waitLock() {}, releaseLock() {} }) },
    ContentService: { MimeType: { JSON: 'json' }, createTextOutput: body => ({ setMimeType: () => body }) },
    MailApp: { sendEmail: (...args) => sent.push(args) },
  };
  vm.createContext(context);
  vm.runInContext(fs.readFileSync('scripts/peco-visitor-relay/Code.gs', 'utf8'), context);
  const input = { secret: 'x'.repeat(40), commentId: '6c6248b1-f4b8-4d18-8b21-6f0a62317048', loungeEntryId: '2026-12-14-0800' };
  const send = (value) => { const contents = JSON.stringify(value); return JSON.parse(context.doPost({ postData: { contents, length: contents.length } })); };
  return { send, sent, input };
}
test('relay sends once, to configured Peco, with identifiers and no submission text', () => {
  const { send, sent, input } = relay();
  assert.equal(send(input).ok, true);
  assert.equal(send(input).duplicate, true);
  assert.equal(sent.length, 1);
  assert.equal(sent[0][0], 'peco@example.test');
  assert.match(sent[0][2], /2026-12-14-0800/);
  assert.doesNotMatch(sent[0][2], /xxxxxxxx/);
});
test('relay refuses invalid credentials and identifiers', () => {
  const { send, sent, input } = relay();
  assert.equal(send({ ...input, secret: 'bad' }).ok, false);
  assert.equal(send({ ...input, loungeEntryId: '../secret' }).ok, false);
  assert.equal(sent.length, 0);
});
