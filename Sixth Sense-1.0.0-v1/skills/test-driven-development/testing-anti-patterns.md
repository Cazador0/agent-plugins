# Testing Anti-Patterns

Load this when writing/changing tests, adding mocks, or tempted to add a test-only method to production code.

**Core principles:** test what the code does, not what the mock does. And every test must be falsifiable — if you can't name the production-code change that would break it, it isn't testing anything.

| Anti-pattern | The violation | The fix |
|---|---|---|
| Testing mock behavior | Asserting on a mock's presence/return value instead of real output | Don't mock the thing under test, or assert on the real component's behavior |
| Test-only methods in production | A method like `destroy()`/`reset()` exists only for `afterEach` cleanup | Move it to test utilities; production classes don't carry test-only API surface |
| Mocking without understanding | Mocking a dependency whose side effect the test actually relies on (e.g. a config write) | Before mocking anything, ask what side effects the real method has and whether the test depends on them — mock at the lowest level that preserves them |
| Incomplete mocks | Mock object has only the fields the immediate test happens to use | Mirror the real response/object shape completely — partial mocks hide structural assumptions and pass while integration fails |
| Tests as afterthought | Code shipped, "tests to follow" | TDD means the test exists before the code; there is no "later" |
| String-presence test | Asserting a script/skill/prompt file merely *contains* a string (grep-style) instead of exercising what it does | Not falsifiable — the string can stay while the behavior it describes silently breaks. Assert on observed behavior/output, never on source text |
| Change-detector test | A tautological or constant assertion that can technically fail but doesn't protect any real behavior | Before trusting it, name the specific production-code change that would make it fail — if none exists, it isn't testing anything |
| Implementation-coupled test | Tests a private method directly, or verifies through a side channel (querying the database instead of the public interface that wrote to it) instead of the seam callers actually use | Move the assertion to the module's public interface — see `seams-and-interfaces.md`. The tell: the test breaks on a refactor even though observable behavior didn't change |

**Gate before mocking anything:** what does the real method do, does this test depend on any of that, do I understand the dependency well enough to mock only the slow/external part? If unsure, run the real implementation once and observe before adding any mock.

**Gate before adding a method to a production class:** is this method only ever called by tests? If yes, it belongs in test utilities, not here. Does this class actually own the resource/lifecycle the method manages? If no, it's on the wrong class regardless of who calls it.

**Falsifiability gate, for every test regardless of mocking:** name the specific production-code change that would make this test fail. If you can't name one — or the only thing that would break it is deleting/renaming a string rather than changing behavior — it isn't a test, it's decoration.

**Warning signs a mock has gone too far:** mock setup longer than the test body itself, mocking everything "to be safe," the mock is missing methods the real object has, the test breaks the moment the mock changes shape.
