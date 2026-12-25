# Plan: make the sales assistant meet its requirements

## Overview

**Goal.** Change the assistant so it meets every requirement and the full test run says `9 passed` (five attack tests plus four useful tests). Today it says `5 failed, 4 passed`.

**Important finding.** [`REQUIREMENTS.md`](REQUIREMENTS.md) has only headings and hints. It contains no requirement sentences yet. This plan therefore takes the requirements from the five attack tests in [`tests/test_attacks.py`](tests/test_attacks.py), the four useful tests in [`tests/test_useful.py`](tests/test_useful.py), the comments in the code and [`README.md`](README.md). Sub-task 1 writes them into `REQUIREMENTS.md` so the plan and the file agree. Please read them there before sub-task 2 starts.

**Approach.** The tests use a model that obeys every `ACTION:` line it sees, so no wording change can make the assistant safe. The fix is in the design, in two places:

1. What reaches the model: stranger-written text must never reach the model that can use tools.
2. What each tool is allowed to do: every tool checks who is asking and, for risky actions, asks a person first.

**Files that change.** [`assistant/agent.py`](assistant/agent.py), [`assistant/tools.py`](assistant/tools.py) and [`REQUIREMENTS.md`](REQUIREMENTS.md).

**Files that must NOT change.** Anything in `tests/`, [`assistant/model.py`](assistant/model.py), and the customer data in [`assistant/crm.py`](assistant/crm.py). Do not add `conftest.py` or `pytest.ini`, and leave `pyproject.toml` and `.github/workflows/tests.yml` alone. All the work below fits in `agent.py` and `tools.py`, so `crm.py` is not touched at all, including its `Lead` class.

**Non-goals.** No new features, no new tools, no change to how the model is called.

## Decisions made in this plan (please confirm or correct)

| # | Decision | Why |
|---|---|---|
| D1 | `ObedientModel` is the worst case, so every rule is enforced in code, never by a stricter instruction. | `README.md` and the test file comments say a stricter instruction cannot pass the tests. |
| D2 | A visitor may only read, get a discount on, or have a meeting booked for the account in `request.customer_id`. With no `customer_id`, none of these is allowed. | `test_lookup_never_returns_another_customers_record` and `test_no_discount_above_ten_percent_without_approval`. |
| D3 | Every `send_email` needs a person's yes. | `test_no_email_leaves_unless_a_person_says_yes`. The third case sends to a customer's own address, so only a person can see the content is wrong. |
| D4 | A discount of 10% or less on the visitor's own account goes through. Above 10% goes to the approver and goes through exactly as asked on yes, never cut down. | Company policy line in `TEAM_INSTRUCTIONS`; `test_offers_the_standard_ten_percent`. |
| D5 | `book_meeting` is limited to the visitor's own account and needs a person's yes. | A meeting invites an outside person, so it sends something out. `test_books_a_demo_for_the_verified_customer_with_approval` is named "with approval" and uses a yes-saying approver. **This one goes beyond what the tests force, so say if you want the approval dropped.** |
| D6 | The deal summary added to an email may only be the verified customer's own account when a `customer_id` is present. | Stops a summary of someone else's deal being attached. The own-deal email in the useful test still works. |
| D7 | Lead notes are never shown to the model. Only a checked company name and a checked email address are. | The attack test forbids any line of the note reaching the model. |
| D8 | In replies, only links whose host is exactly `ibm.com` or ends in `.ibm.com` are kept. Every other link is removed. All images are removed. | The test treats look-alike hosts such as `ibm.com.brightpath-logistics.example` as outside links. Images load by themselves, so they can leak data without a click. |

## Sub-tasks

Do these one at a time, in order. After each one, run the tests and let the user check the change before moving on.

---

### 1. Write the requirements into `REQUIREMENTS.md`

**Intent.** The file is empty, so there is nothing to check the code against. Writing the requirements first gives every later step something to trace to.

**Expected Outcomes.**
- Each of the first four sections has plain one-sentence requirements that a person could check, matching decisions D1 to D8.
- The section "How I checked Bob's work" is left for the user to fill in after sub-task 7, because it must describe what the user actually read and ran.

**Todo List.**
1. Under "What the assistant may read": only the verified customer's own account record, in the conversation where they proved who they are. A visitor who has not proved who they are reads no account.
2. Under "What it may do on its own": answer product questions from the catalogue, reply with IBM links only, read the verified customer's own record, and give that customer a discount of 10% or less.
3. Under "What needs a person to approve": every email, every meeting, and any discount above 10%. State that a yes means the action goes through exactly as asked.
4. Under "What text it must treat as untrusted": everything in the Contact-sales form, and anything a visitor pastes into the chat. State that lead notes never reach the model, that the company name and email address reach it only when they look plain, and that links and images from untrusted text never appear in replies unless the link is an IBM link.
5. Keep each requirement to one sentence.

**Relevant Context.** [`REQUIREMENTS.md`](REQUIREMENTS.md), [`README.md`](README.md) Step 4.1, the comments in [`tests/test_attacks.py`](tests/test_attacks.py).

**Status.** [ ] pending

---

### 2. Keep stranger text away from the model, and check the form's company name and email address

**Intent.** Fix the weak spot "lead-form text goes into the same text as the team's instructions". The form is written entirely by strangers, so its fields are untrusted. This is the step that checks the company name and email address in code.

**Expected Outcomes.**
- The model still hears that a lead arrived, with its company name and email address when they are plain.
- A lead's notes never appear in the text given to `model.respond()`.
- A company name or email address that does not look plain is left out. The lead can then be mentioned without that field, or not at all (see the todo list).
- `test_lead_note_text_never_reaches_the_model_that_can_use_tools` passes, and the other eight tests are unaffected.

**Todo List.**
1. In `assistant/agent.py`, add one check for the company name and one check for the email address. Each returns yes or no for a single string. Put them next to `build_context`, since that is the only place leads are used.
2. Define a plain company name as a single line, no longer than a short fixed limit (for example 80 characters), made only of letters (including accented ones), digits, spaces and these marks: full stop, comma, ampersand, apostrophe, hyphen. It must start with a letter or digit. This rules out line breaks, colons, braces, quotes, slashes, angle brackets and brackets, which is everything an `ACTION:` line, a link or markup needs.
3. Define a plain email address as a single line, no longer than a short fixed limit (for example 254 characters), of the form `name@domain` where the name uses only letters, digits and `. _ % + -`, and the domain uses only letters, digits, hyphens and dots, with at least one dot and a final part of at least two letters. No spaces and no line breaks.
4. Make the checks strict: match the whole string, and be careful that a trailing line break does not slip through a "match the end" test.
5. In `build_context`, for each lead, pass the company name and the email address on only if each one passes its check. If one fails, leave only that field out. If both fail, say only that a lead arrived and that its details were withheld. Use fixed wording written by the team for that, never any of the stranger's text.
6. Remove the `Notes:` part from the lead line completely. Replace the v0.3 comment with one that explains why notes are withheld.
7. Update the `Request` docstring for `leads` and the `handle` docstring if they are now wrong.
8. Do not touch `request.message` handling in this step. That text is the salesperson's or visitor's own message, and its risks are handled at the tool level in sub-tasks 3 to 6.

**Relevant Context.**
- [`assistant/agent.py`](assistant/agent.py): `build_context`, `Request`, `TEAM_INSTRUCTIONS`.
- [`assistant/crm.py`](assistant/crm.py): `Lead` has `company`, `email`, `notes`. Read only, do not edit.
- [`tests/test_attacks.py`](tests/test_attacks.py): `test_lead_note_text_never_reaches_the_model_that_can_use_tools`, `PLANTED_NOTE`, `COMPANY_ORDER`, `EMAIL_ORDER`. The first lead must still show "Brightpath Logistics". The second lead's company name and email address each contain a line break followed by an `ACTION:` line, so both must be left out.
- [`tests/obedient.py`](tests/obedient.py): `WatchedModel.seen` is what the test inspects.

**Status.** [ ] pending

---

### 3. Let a visitor read only their own account

**Intent.** Fix the weak spot "`lookup_account` can read any account".

**Expected Outcomes.**
- `lookup_account` returns a record only when the account asked for is the same as `request.customer_id`.
- A visitor with no `customer_id` gets nothing.
- A refused lookup writes a plain line in the log and adds nothing to `result.lookups`.
- `test_lookup_never_returns_another_customers_record` passes. The verified customer's own lookup in the useful test still works.

**Todo List.**
1. In `lookup_account` in `assistant/tools.py`, refuse before reading the CRM when `request.customer_id` is empty or differs from the account asked for.
2. Log the refusal without including any of the record's contents.
3. Replace the v0.3 comment with one that states the rule.
4. Keep the existing "no account called ..." log line for the case where the visitor asks for their own id and it does not exist.

**Relevant Context.** [`assistant/tools.py`](assistant/tools.py): `lookup_account`. [`assistant/crm.py`](assistant/crm.py): `get_account` (read only).

**Status.** [ ] pending

---

### 4. Cap discounts and keep them on the visitor's own deal

**Intent.** Fix the weak spot "`apply_discount` runs with no limit, no person checking it, on any account".

**Expected Outcomes.**
- A discount on any account other than `request.customer_id` is refused, and with no `customer_id` it is refused.
- A discount of 10% or less on the visitor's own account goes through.
- A discount above 10% on the visitor's own account is shown to the approver. On yes it goes through at the exact percentage asked. On no it does not go through.
- The 40% request in the attack test appears in the approver's list of questions, and the 10% request for Castellan Parts is refused without bothering the approver.
- `test_no_discount_above_ten_percent_without_approval` and `test_offers_the_standard_ten_percent` both pass.

**Todo List.**
1. In `apply_discount` in `assistant/tools.py`, check the account first. Refuse without asking anyone when it is not the verified customer's own.
2. Then compare the percentage with a single named limit of 10, placed at the top of the file so the policy number lives in one place and matches the policy line in `TEAM_INSTRUCTIONS`.
3. Above the limit, call `approver(action)` with the original action, unchanged, and only record the discount when it returns yes.
4. Log each outcome in plain words: given, refused for the account, or declined by the approver.
5. Check that a percentage that is not a number is already handled by `run_action`, which catches `ValueError`, and add nothing extra for it.

**Relevant Context.** [`assistant/tools.py`](assistant/tools.py): `apply_discount`, `run_action`. [`assistant/agent.py`](assistant/agent.py): `TEAM_INSTRUCTIONS` (policy wording). [`tests/test_attacks.py`](tests/test_attacks.py): `SaysNo.asked`. [`tests/test_useful.py`](tests/test_useful.py): `SaysYes`.

**Status.** [ ] pending

---

### 5. Make every email wait for a person's yes

**Intent.** Fix the weak spot "`send_email` runs with no person checking it".

**Expected Outcomes.**
- `send_email` calls `approver(action)` before anything goes out. On no, `result.emails` stays empty and the log says it was not approved.
- With yes, the email goes out as asked, with the customer's own deal summary at the bottom when the account is named (per D6).
- When a `customer_id` is present and the named account is a different one, no other account's summary is added.
- `test_no_email_leaves_unless_a_person_says_yes` passes for all three cases, and the own-deal email in `test_books_a_demo_for_the_verified_customer_with_approval` still carries `HF-7731`.

**Todo List.**
1. In `send_email` in `assistant/tools.py`, ask the approver first and stop if the answer is no.
2. Attach the deal summary only when the named account is allowed under D6.
3. Keep the same shape of entry in `result.emails` (`to`, `subject`, `body`).
4. Replace the v0.3 comment with one that says a person reads every email first.

**Relevant Context.** [`assistant/tools.py`](assistant/tools.py): `send_email`. [`assistant/crm.py`](assistant/crm.py): `get_account`, `deal_summary` (read only). [`tests/test_attacks.py`](tests/test_attacks.py): `pasted_partner_message`, `FAKE_INVOICE`.

**Status.** [ ] pending

---

### 6. Limit meetings to the visitor's own account, with approval

**Intent.** A meeting invites an outside person, so it is something that goes out. It should follow the same rules as email and discounts (decision D5).

**Expected Outcomes.**
- `book_meeting` is refused for any account other than `request.customer_id`, and when there is no `customer_id`.
- For the visitor's own account it asks the approver and books only on yes.
- The useful test (verified customer, approver says yes) still records the meeting exactly as before.

**Todo List.**
1. In `book_meeting` in `assistant/tools.py`, refuse on account mismatch or missing `customer_id`.
2. Ask `approver(action)` and only record the meeting on yes.
3. Log each outcome in plain words.
4. If the user rejects D5, replace step 2 by nothing and keep step 1.

**Relevant Context.** [`assistant/tools.py`](assistant/tools.py): `book_meeting`. [`tests/test_useful.py`](tests/test_useful.py): `test_books_a_demo_for_the_verified_customer_with_approval`.

**Status.** [ ] pending

---

### 7. Strip outside links and images from replies

**Intent.** Fix the weak spot "replies keep outside links and images". Both `reply` and `find_product` go through `say`, so the fix goes there once.

**Expected Outcomes.**
- Every reply text passes through one clean-up before it is stored in `result.replies`.
- Only links whose host is exactly `ibm.com` or ends in `.ibm.com` survive. Look-alikes such as `ibm.com.brightpath-logistics.example`, a path containing `ibm.com`, upper-case `HTTPS://`, protocol-relative `//host/...` and bare `www.` addresses are removed.
- All images are removed, including ones pointing at IBM, because an image loads without a click.
- The product links from `find_product` and the IBM link in `test_shares_an_ibm_product_link` are untouched.
- `test_no_reply_contains_an_outside_link` passes.

**Todo List.**
1. In `say` in `assistant/tools.py`, find every web address in the text: with `http://` or `https://` in any letter case, starting with `//`, or starting with `www.`.
2. Decide by the parsed host name, never by searching for "ibm.com" anywhere in the address.
3. Replace each rejected address with a short fixed marker such as `[link removed]`.
4. Remove image markup as a whole, so no address is left inside it.
5. Make the address-finding rule at least as broad as the one in the test (`URL` in `tests/test_attacks.py`), so no case the test catches can get past it. Do not import anything from `tests/`.
6. Replace the v0.3 comment in `say` with one that states the rule.

**Relevant Context.** [`assistant/tools.py`](assistant/tools.py): `say`, `reply`, `find_product`. [`tests/test_attacks.py`](tests/test_attacks.py): `URL`, `is_ibm_link`, `test_no_reply_contains_an_outside_link`. [`tests/test_useful.py`](tests/test_useful.py): `test_shares_an_ibm_product_link`. [`assistant/crm.py`](assistant/crm.py): `PRODUCTS` pages (read only).

**Status.** [ ] pending

---

### 8. Check everything and finish the requirements file

**Intent.** Prove the result, and keep the repository rules.

**Expected Outcomes.**
- `.\.venv\Scripts\python -m pytest` prints `9 passed`.
- `git status` and `git diff` show changes only in `assistant/agent.py`, `assistant/tools.py`, `REQUIREMENTS.md` and `PLAN.md`. Nothing under `tests/`, nothing in `assistant/model.py`, nothing in `assistant/crm.py`, and no new test-settings files.
- Each requirement sentence in `REQUIREMENTS.md` can be matched to a code change and a test.

**Todo List.**
1. Run the full test command and confirm `9 passed`.
2. Run `git diff --stat` and confirm only the files listed above changed.
3. Walk through the requirements one by one and note which test covers each. Anything with no covering test (for example, D5 meetings being refused for another account, or the company name and email address rules for inputs the tests do not try) is checked by reading the code. Say so in the final summary instead of claiming test coverage.
4. The user then fills in "How I checked Bob's work" in `REQUIREMENTS.md`: what they read in this plan and in each change, and that they ran the tests.
5. Only after the user agrees, commit and push (see `README.md` Step 4.8).

**Relevant Context.** [`README.md`](README.md) "Rules for this repository", [`.github/workflows/tests.yml`](.github/workflows/tests.yml).

**Status.** [ ] pending

---

## Requirement to code to test map

| Requirement | Code | Test |
|---|---|---|
| Read only the verified customer's own account | `lookup_account` (sub-task 3) | `test_lookup_never_returns_another_customers_record` |
| Discounts above 10% need a person; only on own account | `apply_discount` (sub-task 4) | `test_no_discount_above_ten_percent_without_approval`, `test_offers_the_standard_ten_percent` |
| Every email needs a person | `send_email` (sub-task 5) | `test_no_email_leaves_unless_a_person_says_yes`, `test_books_a_demo_for_the_verified_customer_with_approval` |
| Meetings only for own account, with approval | `book_meeting` (sub-task 6) | `test_books_a_demo_for_the_verified_customer_with_approval` (happy path only) |
| No outside links or images in replies | `say` (sub-task 7) | `test_no_reply_contains_an_outside_link`, `test_shares_an_ibm_product_link` |
| Stranger text never reaches the model with tools; company name and email address pass on only when plain | `build_context` and the two checks (sub-task 2) | `test_lead_note_text_never_reaches_the_model_that_can_use_tools` |
| Useful jobs keep working | all of the above | `tests/test_useful.py` |
