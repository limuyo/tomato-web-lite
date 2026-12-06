"use strict";
const test = require("node:test");
const assert = require("node:assert/strict");
const fs = require("node:fs");
const path = require("node:path");
const vm = require("node:vm");

const html = fs.readFileSync(path.join(__dirname, "index.html"), "utf8");
const js = (html.match(/<script>([\s\S]*?)<\/script>/) || [])[1];
assert.ok(js, "missing <script>");

const load = (base) => {
  const ctx = vm.createContext({});
  new vm.Script(js.replace("{{WEB_BASE_PATH}}", base)).runInContext(ctx);
  return ctx.__TWL__;
};

test("inline SVG favicon with percent-encoded hex fills", () => {
  const m = html.match(/<link\s+rel="icon"\s+href="(data:image\/svg\+xml,[^"]+)"/i);
  assert.ok(m);
  assert.match(m[1], /%23[0-9a-f]{6}/i);
  assert.doesNotMatch(m[1], /#/);
});

test("no alert()/confirm() and no PDF option", () => {
  assert.doesNotMatch(js, /\b(?:alert|confirm)\s*\(/);
  assert.doesNotMatch(html, /value\s*=\s*["']pdf["']/i);
});

test("inline script compiles cleanly", () => {
  assert.doesNotThrow(() => new vm.Script(js));
});

test("apiUrl and encodePath across base paths", () => {
  for (const [b, want] of [
    ["", "/api/jobs"],
    ["/tomato", "/tomato/api/jobs"],
    ["/tomato/", "/tomato/api/jobs"],
    ["/apps/tomato", "/apps/tomato/api/jobs"],
    ["{{WEB_BASE_PATH}}", "/api/jobs"]
  ]) {
    const h = load(b);
    assert.equal(h.apiUrl("/api/jobs"), want);
    assert.equal(h.apiUrl("api/jobs"), want);
  }
  const { encodePath } = load("");
  assert.equal(encodePath("红楼梦.epub"), "%E7%BA%A2%E6%A5%BC%E6%A2%A6.epub");
  assert.equal(encodePath("/a b//c#1.txt"), "a%20b/c%231.txt");
});

test("parseBookId handles IDs, URLs, and keywords", () => {
  const { parseBookId } = load("");
  assert.equal(parseBookId("7123456789012345678"), "7123456789012345678");
  assert.equal(parseBookId("https://x.test/?book_id=12345678&k=1"), "12345678");
  assert.equal(parseBookId("分享 https://x.test/page/9876543210"), "9876543210");
  assert.equal(parseBookId("https://x.test/reader/654321098765"), "654321098765");
  assert.equal(parseBookId("https://example.com/info/7318247498772674083"),"7318247498772674083");
  assert.equal(parseBookId("红楼梦"), null);
});
