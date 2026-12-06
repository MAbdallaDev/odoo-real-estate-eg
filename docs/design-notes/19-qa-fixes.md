# 19 — QA round fixes (v1.1)

What the hand test of the release candidate found, and why each fix is where it is. The candidate
was `release/1.1` run on a separate server and database, with every role used through the
browser and the API. Five bugs were fixed (PR 40); every fix has a test, and each was retested by
hand on a copy of the QA database.

| # | Bug | Cause | Fix |
|---|---|---|---|
| 1 | PUT, DELETE, PATCH on `/api/v1/...` answered an HTML 405 page (breaks BR-58) | Werkzeug raises `MethodNotAllowed` while the URL is matched, before a controller runs | `ir.http._match` of the portal addon catches it for API paths and matches a catch-all JSON route (note 12) |
| 2 | A contract card read 4,617,000 paid on a 4,275,000 price | `amount_paid` includes the maintenance deposit, which is not part of the price | Add-only field `price_paid`; the percent and the paid figures use it (note 17) |
| 3 | A payment of another customer, or one used by another open reservation, could be linked; the second reservation then showed the money as received | BR-52 was checked only when the manager reserved | `@api.constrains("payment_id", "partner_id")` on the reservation: the same two checks when the payment is linked |
| 4 | A project accepted a negative reservation amount, a unit a negative bedroom count (the import wizard refused both) | No check on the form path | Two database `CHECK` constraints with Arabic messages |
| 5 | Refusing a cheque or reservation state change named the states in English for an Arabic user | The message read a plain Python list of states | It reads the field's selection (`_description_selection`), which is translated |

## Choices worth knowing

- **Constraint, not a write guard, for the payment link.** A constraint runs on every path
  (form, RPC, import), and a `ValidationError` rolls the whole write back, so a wrong payment never
  stays linked. The messages are the existing ones, so no new translation is needed.
- **Database constraints for the negative values.** A `CHECK` also holds for imports and SQL
  scripts. Cost: a database that already holds a negative value cannot be upgraded until the value
  is set to 0 (Odoo logs "check constraint ... is violated by some row" and skips it). The QA
  database held two such rows from the test itself.
- **Add-only API change.** `price_paid` is a new field; `amount_paid` keeps its meaning for API
  clients (BR-66, BR-67).
- **Left as they are on purpose:** past expiry dates typed by a manager, the language of chatter
  text, and the wording "due before delivery".

## Testing

`test_qa_fixes.py` (the two constraints, the translated state names), the changed reservation tests
(a payment of another customer and a reused payment are refused at link time), and portal tests for
`price_paid` and the JSON 405. A negative test that makes the database raise must mute
`odoo.sql_db` around the whole block, flush inside it, or CI fails on the ERROR line (the log
check): that is how PR 40 failed its first CI run.

## Explain-back questions

Answer in your own words in [`../learning-log.md`](../learning-log.md#story-19--qa-round-fixes).

1. Why can a controller not answer a wrong HTTP method, and where does the fix live instead?
2. Why is the payment check a constraint on the reservation and not part of `action_reserve`?
3. What happens when you upgrade a database that already holds a negative reservation amount, and
   why is that acceptable?
