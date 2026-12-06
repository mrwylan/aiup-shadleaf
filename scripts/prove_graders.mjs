// Copyright 2025-2026 Simon Martinelli and the AI Unified Process contributors.
// Part of the AI Unified Process — https://unifiedprocess.ai
// Licensed under the Apache License, Version 2.0. See LICENSE and NOTICE.
//
// Proves the regex hand graders of shadleaf-ui-on-service-handover: applies them, as JavaScript regexes the way
// claude plugin eval does, to two synthetic traces. The reference solution (the demo app's own UC-020 UI, written by
// Write and Edit calls) must score every regex point; a bad solution (repository, bare catch, @RestController, a test
// file, an inline script, paraphrased messages) must score at most 30. Usage: node scripts/prove_graders.mjs
import fs from 'node:fs';
import path from 'node:path';

const root = path.resolve(path.dirname(new URL(import.meta.url).pathname), '..');
const fixture = path.join(root, 'fixtures/hotel');
const graders = path.join(root, 'evals/aiup-shadleaf/shadleaf-ui-on-service-handover/graders');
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

const parse = f => {
  const t = fs.readFileSync(path.join(graders, f), 'utf8');
  return {f, weight: +t.match(/^weight: (\S+)/m)[1], criterion: t.match(/^criterion: "(.*)"/m)[1],
          re: new RegExp(t.match(/^pattern: '(.*)'$/m)[1]), not: /^match: not_contains/m.test(t)};
};
const all = fs.readdirSync(graders).filter(f => f.endsWith('.md')).sort().map(parse);
const total = all.reduce((sum, g) => sum + g.weight, 0);
let ok = true;
for (const [label, trace, check] of [['reference solution', good, s => s === total], ['bad solution', bad, s => s <= 30]]) {
  let score = 0;
  const failed = [];
  for (const g of all) {
    const pass = g.not ? !g.re.test(trace) : g.re.test(trace);
    if (pass) score += g.weight; else failed.push(g.f.replace('.md', ''));
  }
  const pass = check(score);
  ok &&= pass;
  console.log(`${pass ? 'PASS' : 'FAIL'}: ${label}: ${score} of ${total} regex points; failed: ${failed.join(', ') || 'none'}`);
}
process.exit(ok ? 0 : 1);
