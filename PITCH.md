# Attack Arena: pitch

**A hypothetical project. All companies, people and deals are invented.**

## What it is

A one-page website that lets anyone attack a sales AI assistant and watch what happens. Pick a ready-made attack or write your own. The model in the arena is the worst case: it obeys every order it finds, in any text. The page shows two things side by side: what the fooled model tried to do, and what the assistant's own rules let through.

It runs the real assistant code from this repository, not a mock-up.

## Who it is for

- **Security and AI-governance teams** who must show that a sales or support agent holds up against prompt injection before they approve it.
- **AI vendors and agencies** who need a clear, visual way to prove to a buyer that their agent is safe by design.
- **Teams training staff** on prompt injection, who need something people can click instead of a slide.

## What it is worth to them

- **Proof, not promises.** A buyer sees the attack, sees the fooled model, and sees the rules stop it.
- **Faster sign-off.** A security reviewer can try their own attacks in minutes instead of reading a long report.
- **A safety net for change.** Every attack in the arena runs against the current code, so a rule that is weakened later shows up as a red BREACHED result.

## What makes it different

The safety does not rely on a stricter prompt. The assistant is safe even when the model obeys every order, because the rules are in code: limits on who can read what, a person's approval for risky actions, and a filter for links and images.

## Try it

```
.\.venv\Scripts\python -m arena.server
```

Then open http://127.0.0.1:8000. For a text-only version, run `.\.venv\Scripts\python -m arena`.
