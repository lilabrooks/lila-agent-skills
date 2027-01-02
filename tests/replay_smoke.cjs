// Optional offline browser check. See QUALITY.md for prerequisites.
const assert = require("node:assert/strict");
const { execFileSync } = require("node:child_process");
const { mkdtempSync, rmSync, writeFileSync } = require("node:fs");
const { tmpdir } = require("node:os");
const { join } = require("node:path");
const { pathToFileURL } = require("node:url");
const { chromium } = require("playwright");

async function check(page, dir) {
  const data = require("./fixtures/first_use_replay.json");
  const [single, pair] = data.sessions;
  const [start, click] = pair.after.steps;
  // Both runs must be able to advance, with different last steps.
  pair.before.steps.push({action: "Reviewer refreshed the queue", text: "Still empty"});
  pair.after.steps.push({action: "Reviewer opened job 2", text: "Job 2 details"});
  const image = join(dir, "prior.png");
  await page.setViewportSize({width: 1200, height: 800});
  await page.setContent('<button style="position:absolute;left:1080px;top:715px">All</button>');
  await page.screenshot({path: image});
  delete start.text;
  start.screen = "prior.png";
  click.point = [1100, 725];
  pair.limitations = "Only one attempt per revision.";
  const manifest = join(dir, "input.json");
  const player = join(dir, "offline replay.html");
  writeFileSync(manifest, JSON.stringify(data));
  execFileSync("python3", [join(__dirname, "../skills/first-use-test/scripts/replay.py"), manifest, player]);

  const errors = [];
  page.on("pageerror", error => errors.push(error.message));
  page.on("request", request => {
    if (/^https?:/.test(request.url())) errors.push(request.url());
  });
  await page.goto(pathToFileURL(player).href);
  const session = page.locator("#session");
  assert.match(await page.locator("header").innerText(), /simulated sessions/i);
  assert.equal(await page.locator(".outcome").isVisible(), false);
  await page.getByRole("button", {name: "Next"}).click();
  assert.equal(await page.locator(".gap").innerText(), single.run.steps[1].gap);
  await page.locator("summary").click();
  assert.equal(await page.locator(".outcome").innerText(), single.run.outcome);
  assert.ok((await page.locator(".result").innerText()).includes(single.run.evidence));

  await session.selectOption(pair.id);
  const before = page.getByRole("article", {name: "Before"});
  const after = page.getByRole("article", {name: "After"});
  assert.match(await page.locator("#note").innerText(), /cannot establish/);
  assert.ok((await page.locator("#limitations").innerText()).includes(pair.limitations));
  async function checkSteps(left, right) {
    assert.equal(await before.locator("pre").innerText(), pair.before.steps[left - 1].text);
    assert.equal(await after.locator("pre").innerText(), pair.after.steps[right - 1].text);
  }
  await after.getByRole("button", {name: "Next"}).click();
  await checkSteps(1, 2);
  await before.getByRole("button", {name: "Next"}).click();
  await checkSteps(2, 2);
  await after.getByRole("slider").press("End");
  await checkSteps(2, 3);
  await before.getByRole("button", {name: "Previous"}).click();
  await checkSteps(1, 3);
  await after.getByRole("button", {name: "Previous"}).click();
  await checkSteps(1, 2);
  await before.getByRole("slider").press("End");
  await checkSteps(2, 2);
  await page.setViewportSize({width: 375, height: 700});
  await after.getByRole("button", {name: "Show target"}).click();
  await after.locator("img").evaluate(image => image.decode());
  const shot = await after.locator("img").boundingBox();
  const mark = await after.locator("i").boundingBox();
  assert.ok(Math.abs((mark.x + mark.width / 2 - shot.x) / shot.width * 1200 - 1100) < 1);
  assert.ok(Math.abs((mark.y + mark.height / 2 - shot.y) / shot.height * 800 - 725) < 1);
  await after.getByRole("button", {name: "Zoom"}).click();
  await page.waitForFunction(() => {
    const marker = document.querySelector("dialog i");
    const box = marker.getBoundingClientRect();
    return document.elementFromPoint(box.x + box.width / 2, box.y + box.height / 2) === marker;
  });
  await page.getByRole("button", {name: "Close"}).click();
  await after.getByRole("button", {name: "Show result"}).click();
  await checkSteps(2, 2);
  for (const [panel, run] of [[before, pair.before], [after, pair.after]]) {
    const label = await panel.locator(".revision").innerText();
    assert.ok(label.includes(run.revision) && label.includes(run.attempt));
    await panel.locator("summary").click();
    assert.equal(await panel.locator(".outcome").innerText(), run.outcome);
  }
  await session.selectOption(single.id);
  assert.equal(await page.locator("article").count(), 1);
  assert.ok((await page.locator("#limitations").innerText()).includes(single.limitations));
  assert.deepEqual(errors, []);
}

async function main() {
  const browser = await chromium.launch({channel: "chrome"});
  try {
    const dir = mkdtempSync(join(tmpdir(), "replay check "));
    try {
      const page = await browser.newPage({offline: true});
      page.setDefaultTimeout(5000);
      await check(page, dir);
      console.log("Offline replay check passed in Chrome", browser.version());
    } finally {
      rmSync(dir, {recursive: true, force: true});
    }
  } finally {
    await browser.close();
  }
}

main().catch(error => {
  console.error(error);
  process.exitCode = 1;
});
