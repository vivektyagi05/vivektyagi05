# 🧸 Debug Teddy: my debugging playbook

> If I can't explain it to Teddy, I don't understand it yet.

Teddy is a rubber duck with better fur. This is the routine I follow *before* I change a single line.

## The five questions

1. **What did I expect to happen?** Write it as one sentence.
2. **What actually happened?** Copy the exact error or output. Read it slowly, top to bottom.
3. **Can I reproduce it in the smallest possible way?** Strip the code until only the bug is left. If I can't reproduce it, I don't understand it.
4. **What changed last?** `git diff`, `git log -p`, last dependency update, last config edit.
5. **What will this teach me?** One sentence in my notes, so the bug never needs to come back.

## Habits Teddy approves

- 🔬 **Reproduce first, fix second.** Never "fix" what I can't trigger on demand.
- 🧪 **Check the boring things first:** env variables, ports, typos in route names, token headers, CORS.
- 🪓 **Bisect.** Comment out half. Which half still breaks? Repeat.
- 🏗️ **Run the real build**, not only the dev server. Some bugs live only in production builds.
- 📝 **Fix the root cause**, not the symptom. A `try/catch` that hides an error is not a fix.
- 🔁 **Add a test or a note** so the same bug is caught next time.

## Quick triage for web apps

| Symptom | First thing Teddy checks |
|---|---|
| `401 / 403` | Is the token sent? Is it expired? Does the role guard match the route? |
| `CORS error` | Origin, credentials flag and preflight (`OPTIONS`) handling on the server |
| Works locally, fails deployed | Environment variables, build output, base URL, case-sensitive file names |
| Data not saving | Request payload vs schema validation, async/await missing, wrong collection |
| UI not updating | State mutation, missing dependency in `useEffect`, stale closure |
| Slow endpoint | Missing index, N+1 queries, unbounded response size |

## After the fix

Run `python -m teddy lesson`. It asks for the bug, the root cause and the lesson, saves them, and the README
shows the newest three automatically. That tiny habit is what turns bugs into a visible learning record.

The format Teddy expects:

```text
Bug:        <one line>
Root cause: <one line>
Fix:        <one line>
Lesson:     <one line>   <- the part that actually makes me better
```
