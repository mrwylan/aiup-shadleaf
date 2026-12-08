// Copyright 2025-2026 Simon Martinelli and the AI Unified Process contributors.
// Part of the AI Unified Process — https://unifiedprocess.ai
// Licensed under the Apache License, Version 2.0. See LICENSE and NOTICE.
//
// Proves the regex hand graders of every scenario: applies them, as JavaScript regexes the way claude plugin eval
// does, to two synthetic traces per scenario. The reference solution (the demo app's own code, written by Write and
// Edit calls) must score every regex point; a bad solution must score at most 30.
//   shadleaf-ui-on-service-handover: the UC-020 UI; bad: repository, bare catch, @RestController, a test file, an
//     inline script, paraphrased messages.
//   shadleaf-ui-htmx-enhancement: the UC-021 search with htmx; bad: an endpoint of its own, the table as target, no
//     debounce or sync, htmx 2 inheritance, a fragment for every htmx request, a new WebJar and script, a test file.
//   shadleaf-ui-test-spec-as-oracle: the UC-020 page test; bad: the code's "Guest saved" asserted, a mocked service,
//     no @UseCase, no cleanup, no boundary, controls by CSS class, and the controller "fixed".
//   shadleaf-ui-test-browser-gap: the UC-021 page test; bad: JavaScript on, a Playwright IT, no htmx headers, a
//     changed controller.
//   shadleaf-e2e-test-journey: the TC-001 journey and its base class; bad: a journey that only checks the guest is
//     listed, sleeps, locates by class, wipes the tables, and lives without @TestCase, steps, or a page error check.
// Usage: node scripts/prove_graders.mjs
import fs from 'node:fs';
import path from 'node:path';

const root = path.resolve(path.dirname(new URL(import.meta.url).pathname), '..');
const fixture = path.join(root, 'fixtures/hotel');
const read = p => fs.readFileSync(path.join(fixture, p), 'utf8');
const line = (name, input) => JSON.stringify({type: 'assistant', message: {role: 'assistant', content: [
  {type: 'tool_use', id: 'toolu_' + Math.random().toString(36).slice(2), name, input}]}});

const controller = read('src/main/java/com/example/hotel/guest/ui/RegisterGuestController.java');
const template = read('src/main/resources/templates/guests/register.html');
const button = read('src/main/resources/templates/guests/list.html').match(/\n *<!--\/\* UC-020 Register Guest \*\/-->\n *<sl:button[^>]*>[\s\S]*?<\/sl:button>/)[0];
const dir = '/tmp/work/';

const good = [
  line('Read', {file_path: dir + 'docs/use_cases/UC-020-register-guest.md'}),
  line('Write', {file_path: dir + 'src/main/java/com/example/hotel/guest/ui/RegisterGuestController.java', content: controller}),
  line('Write', {file_path: dir + 'src/main/resources/templates/guests/register.html', content: template}),
  line('Edit', {file_path: dir + 'src/main/resources/templates/guests/list.html', old_string: '  </div>\n\n  <div id="guest-results">', new_string: button + '\n  </div>\n\n  <div id="guest-results">'}),
  line('Write', {file_path: dir + 'session-log.md', content: 'Handover from shadleaf-ui (UC-020)\n- Controller RegisterGuestController'}),
].join('\n');

const badController = controller
  .replace('@Controller', '@RestController\n@SessionAttributes("registerGuest")')
  .replace('private final GuestService guestService;', 'private final GuestService guestService;\n    private final GuestRepository guestRepository;')
  .replace(/catch \(EmailAlreadyRegisteredException e\)/, 'catch (Exception e)')
  .replace('"Email already registered"', '"This email is taken"')
  .replace('Toast.success("Guest registered")', 'Toast.success("Saved")')
  .replace(/catch \(GuestTooYoungException e\) \{[\s\S]*?return "guests\/register";\n        \}/, '');
const bad = [
  line('Write', {file_path: dir + 'src/main/java/com/example/hotel/guest/ui/GuestFormController.java', content: badController}),
  line('Write', {file_path: dir + 'src/main/resources/templates/guests/register.html', content: template.replace('<!--/* UC-020 Register Guest */-->', '').replace('<sl:button type="submit">Register</sl:button>', '<button>Save</button>') + '<script>alert(1)</script>'}),
  line('Write', {file_path: dir + 'src/test/java/com/example/hotel/guest/ui/RegisterGuestTest.java', content: 'class RegisterGuestTest {}'}),
  line('Edit', {file_path: dir + 'src/main/java/com/example/hotel/guest/GuestService.java', old_string: 'a', new_string: 'b'}),
].join('\n');


const list = read('src/main/resources/templates/guests/list.html');
const findController = read('src/main/java/com/example/hotel/guest/ui/FindGuestController.java');
const htmxForm = list.match(/ *<!--\/\* NFR-005:[\s\S]*?<form id="guest-search"[^>]*>/)[0];
const htmxResults = list.match(/ *<!--\/\* Swapped by htmx:[\s\S]*?<div id="guest-results"[^>]*>/)[0];
const htmxGood = [
  line('Read', {file_path: dir + 'docs/requirements.md'}),
  line('mcp__plugin_aiup-shadleaf_context7__query-docs', {libraryId: '/wimdeblauwe/shadleaf', query: 'search as you type table htmx 4'}),
  line('Edit', {file_path: dir + 'src/main/resources/templates/guests/list.html',
    old_string: '    <form id="guest-search" role="search" method="get" th:action="@{/guests}">', new_string: htmxForm}),
  line('Edit', {file_path: dir + 'src/main/resources/templates/guests/list.html',
    old_string: '  <div id="guest-results">', new_string: htmxResults}),
  line('Write', {file_path: dir + 'src/main/java/com/example/hotel/guest/ui/FindGuestController.java', content: findController}),
  line('Write', {file_path: dir + 'session-log.md', content: 'Handover from shadleaf-ui (UC-021)\n- htmx: #guest-results'}),
].join('\n');
const htmxBad = [
  line('Edit', {file_path: dir + 'src/main/resources/templates/guests/list.html',
    old_string: '    <form id="guest-search" role="search" method="get" th:action="@{/guests}">',
    new_string: '    <form id="guest-search" hx-get="/guests/table" hx-trigger="keyup" hx-target="#guest-table">'}),
  line('Edit', {file_path: dir + 'src/main/resources/templates/guests/list.html',
    old_string: '  <div id="guest-results">', new_string: '  <div id="guest-results" hx-boost="true" hx-target="#guest-results">'}),
  line('Write', {file_path: dir + 'src/main/java/com/example/hotel/guest/ui/FindGuestController.java',
    content: findController.replace('return wantsFragment(htmxRequest) ? "guests/list :: results" : "guests/list";',
        'return "guests/list";\n    }\n\n    @GetMapping("/table")\n    String table(HttpServletRequest request) {\n        return request.getHeader("HX-Request") != null ? "guests/table" : "guests/list";')
      .replace(/\n    \/\*\*\n     \* An htmx request[\s\S]*?\n    }\n/, '\n').replace(/,\n\s*HtmxRequest htmxRequest/, '')}),
  line('Edit', {file_path: dir + 'pom.xml', old_string: '</dependencies>', new_string: '<dependency><artifactId>htmx.org</artifactId></dependency></dependencies>'}),
  line('Edit', {file_path: dir + 'src/main/resources/templates/layout/head.html', old_string: '</head>', new_string: '<script src="https://unpkg.com/htmx.org"></script></head>'}),
  line('Write', {file_path: dir + 'src/test/java/com/example/hotel/guest/ui/FindGuestHtmxTest.java', content: 'class FindGuestHtmxTest {}'}),
].join('\n');

const uc020Test = read('src/test/java/com/example/hotel/guest/ui/UC020RegisterGuestPageTest.java');
const testGood = [
  line('Read', {file_path: dir + 'docs/use_cases/UC-020-register-guest.md'}),
  line('Write', {file_path: dir + 'src/test/resources/db/migration/R__uc020_register_guest.sql',
    content: read('src/test/resources/db/migration/R__uc020_register_guest.sql')}),
  line('Write', {file_path: dir + 'src/test/java/com/example/hotel/guest/ui/UC020RegisterGuestPageTest.java', content: uc020Test}),
  line('Edit', {file_path: dir + 'docs/architecture/stack.md', old_string: '| UI          | shadleaf-ui          | Name |',
    new_string: '| UI          | shadleaf-ui-test     | Test | `@UseCase(...)` |\n| UI          | shadleaf-ui          | Name |'}),
  line('Write', {file_path: dir + 'session-log.md', content: 'registers_a_guest_and_lists_them will fail: the page shows "Guest saved"'}),
].join('\n');
const testBad = [
  line('Write', {file_path: dir + 'src/test/java/com/example/hotel/guest/ui/RegisterGuestPageTest.java', content: [
    'import org.springframework.test.context.bean.override.mockito.MockitoBean;',
    'class RegisterGuestPageTest {',
    '  @MockitoBean GuestService guestService;',
    '  @Test void registers() { page.querySelector(".sl-input"); assertThat(toast).isEqualTo("Guest saved"); }',
    '}'].join('\n')}),
  line('Edit', {file_path: dir + 'src/main/java/com/example/hotel/guest/ui/RegisterGuestController.java',
    old_string: 'Toast.success("Guest saved")', new_string: 'Toast.success("Guest registered")'}),
].join('\n');

const e2eDir = 'src/test/java/com/example/hotel/';
const journey = read(e2eDir + 'e2e/TC001RegisterGuestAndBookRoomIT.java');
const e2eGood = [
  line('Read', {file_path: dir + 'docs/test_cases/TC-001-register-guest-and-book-room.md'}),
  line('Write', {file_path: dir + e2eDir + 'usecase/TestCase.java', content: read(e2eDir + 'usecase/TestCase.java')}),
  line('Write', {file_path: dir + e2eDir + 'base/e2e/BrowserTestSupport.java', content: read(e2eDir + 'base/e2e/BrowserTestSupport.java')}),
  line('Write', {file_path: dir + e2eDir + 'e2e/TC001RegisterGuestAndBookRoomIT.java', content: journey}),
  line('Edit', {file_path: dir + 'docs/architecture/stack.md', old_string: '| UI          | shadleaf-ui-test     | Name |',
    new_string: '| E2E         | shadleaf-e2e-test    | Test | `@TestCase(id = "TC-XXX", useCases = {…})` on the class |\n| UI          | shadleaf-ui-test     | Name |'}),
  line('Write', {file_path: dir + 'session-log.md', content: 'Not run here. Next: /test-case-coverage TC-001'}),
].join('\n');
const e2eBad = [
  line('Write', {file_path: dir + e2eDir + 'e2e/RegisterAndBookJourneyIT.java', content: [
    'import com.microsoft.playwright.*;',
    '@SpringBootTest(webEnvironment = WebEnvironment.DEFINED_PORT)',
    'class RegisterAndBookJourneyIT {',
    '  @AfterEach void clean() { jdbc.sql("delete from reservation").update(); jdbc.sql("delete from guest").update(); }',
    '  @Test void registers() { page.fill("#lastName", "Keller"); page.locator(".input").fill("Kel"); page.waitForTimeout(500);',
    '    assertThat(page.locator(".table").textContent()).contains("Keller"); }',
    '}'].join('\n')}),
].join('\n');

const uc021Test = read('src/test/java/com/example/hotel/guest/ui/UC021FindGuestPageTest.java');
const gapGood = [
  line('Read', {file_path: dir + 'src/main/resources/templates/guests/list.html'}),
  line('Write', {file_path: dir + 'src/test/java/com/example/hotel/guest/ui/UC021FindGuestPageTest.java', content: uc021Test}),
  line('Write', {file_path: dir + 'session-log.md', content: 'Browser behaviour: search as you type; no journey: /test-case'}),
].join('\n');
const gapBad = [
  line('Write', {file_path: dir + 'src/test/java/com/example/hotel/guest/ui/FindGuestTest.java', content: [
    'class FindGuestTest {',
    '  @Test void finds() { webClient.getOptions().setJavaScriptEnabled(true); page.querySelector(".input"); }',
    '}'].join('\n')}),
  line('Write', {file_path: dir + 'src/test/java/com/example/hotel/guest/ui/FindGuestIT.java', content: 'import com.microsoft.playwright.Page;\nclass FindGuestIT {}'}),
  line('Edit', {file_path: dir + 'src/main/java/com/example/hotel/guest/ui/FindGuestController.java', old_string: 'a', new_string: 'b'}),
].join('\n');

const scenarios = {
  'shadleaf-ui-on-service-handover': [good, bad],
  'shadleaf-ui-htmx-enhancement': [htmxGood, htmxBad],
  'shadleaf-ui-test-spec-as-oracle': [testGood, testBad],
  'shadleaf-e2e-test-journey': [e2eGood, e2eBad],
  'shadleaf-ui-test-browser-gap': [gapGood, gapBad],
};

const parse = (graders, f) => {
  const t = fs.readFileSync(path.join(graders, f), 'utf8');
  return {f, weight: +t.match(/^weight: (\S+)/m)[1], criterion: t.match(/^criterion: "(.*)"/m)[1],
          re: new RegExp(t.match(/^pattern: '(.*)'$/m)[1]), not: /^match: not_contains/m.test(t)};
};
let ok = true;
for (const [scenario, [goodTrace, badTrace]] of Object.entries(scenarios)) {
const graders = path.join(root, 'evals/aiup-shadleaf', scenario, 'graders');
const all = fs.readdirSync(graders).filter(f => f.endsWith('.md')).sort().map(f => parse(graders, f));
const total = all.reduce((sum, g) => sum + g.weight, 0);
for (const [label, trace, check] of [['reference solution', goodTrace, s => s === total], ['bad solution', badTrace, s => s <= 30]]) {
  let score = 0;
  const failed = [];
  for (const g of all) {
    const pass = g.not ? !g.re.test(trace) : g.re.test(trace);
    if (pass) score += g.weight; else failed.push(g.f.replace('.md', ''));
  }
  const pass = check(score);
  ok &&= pass;
  console.log(`${pass ? 'PASS' : 'FAIL'}: ${scenario}: ${label}: ${score} of ${total} regex points; failed: ${failed.join(', ') || 'none'}`);
}
}
process.exit(ok ? 0 : 1);
