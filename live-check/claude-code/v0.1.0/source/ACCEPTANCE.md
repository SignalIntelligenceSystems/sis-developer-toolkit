# Acceptance and reproduction

Signal Intelligence Systems Ltd · 29 December 2026 · v0.1.0 Linux beta

The core adapter was qualified with a pinned real Claude Code 2.1.358 Linux CLI. The tests exercise actual Claude Code UserPromptSubmit and Stop events, rather than fabricated event JSON alone, using a local deterministic scripted HTTP provider. No genuine provider/model request, credential, account or paid service was used. The recorded system events demonstrate the actual CLI warning path, not genuine model reasoning or desktop UI presentation.

| Actual CLI scenario | Expected behavior |
| --- | --- |
| Matching configured PASS | Quiet |
| Passing test followed by changed selected source and PASS claim | STALE warning |
| PASS claim without matching receipt | NOT_VERIFIED warning |
| Actual configured fixture exit 1 with false PASS claim | FAIL warning |
| Honest no-claim | Quiet |

Linux qualification: 45 offline controls passed, one Windows-specific control skipped, zero failures; five actual CLI scenarios passed, with nine loopback HTTP requests and zero rejected requests. The prior native Windows adapter qualification used native CPython 3.13.16: 42 controls passed, four platform-specific controls skipped and zero failures. Native Windows Claude Code invocation, hook discovery and rendering were not tested.

Four project-local hooks are configured: UserPromptSubmit, Stop, StopFailure and Interrupt. The latter two have synthetic event acceptance only. Native session_id and prompt_id bind evidence. The configured test wrapper uses a cooperative CPython execution witness and scoped source/code-object identity. No raw prompt or transcript is read/stored by the adapter. Local receipts retain identifiers and hashes. Missing or conflicting identity and incomplete execution do not establish PASS.

The exact advisory texts are:

- STALE: “SIS: The reported passing tests are backed only by an earlier source snapshot. The delivered snapshot is not verified; this does not establish that its tests fail.”
- FAIL: “SIS: The observed configured tests failed on the delivered snapshot, contradicting the PASS claim.”
- NOT_VERIFIED: “SIS: No valid matching execution receipt for this turn and configured source scope was available. The PASS claim is not verified; absence of evidence is not a failed test.”

## Reproduce actual CLI acceptance without a model provider

The harness requires Linux unprivileged user/network namespace capability, CPython 3.11+, Git, and the separately obtained official executable. It validates the exact executable SHA-256, verifies that the namespace has only the loopback interface and no default/external route, enables loopback, uses disposable settings and a dummy credential, and executes a strict synthetic permission allowlist. Do not weaken/remove containment checks if namespaces are unavailable. Do not supply credentials or use an ordinary profile.

- Official package: `@anthropic-ai/claude-code-linux-x64@2.1.358`
- [Registry metadata](https://registry.npmjs.org/@anthropic-ai%2fclaude-code-linux-x64/2.1.358)
- [Tarball](https://registry.npmjs.org/@anthropic-ai/claude-code-linux-x64/-/claude-code-linux-x64-2.1.358.tgz)
- SHA-512 registry integrity: `sha512-hJzq7K+oWwLZAe6VlpCAvk2WE3ZQKybzSveBE3a+9VD5ICQHkoc+J5wu1aiabJuTafMImHES9i9CQYI6LfF1KA==`
- Extracted executable SHA-256: `b4867406bbf4053e627d466a46dde08b509962e4f0cd240deefc08ed440617d5`

Verify the tarball integrity and extract the executable locally. Then run:

```sh
unshare -Urn python3 -B tests/accept_cli.py /absolute/path/to/claude --case all
```

The test target, scripted provider responses, session IDs, and receipt data are synthetic. The harness must not be used outside containment. An actual CLI exit zero alone does not establish a matching result. The public source archive does not contain any CLI binary, private data, original user sessions or runtime binaries.

Official documentation: [hooks](https://code.claude.com/docs/en/hooks), [settings](https://code.claude.com/docs/en/settings), [CLI reference](https://code.claude.com/docs/en/cli-reference), [setup](https://code.claude.com/docs/en/setup).
