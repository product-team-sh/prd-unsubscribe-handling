# PRD: Unsubscribe that always works

**Design of record:** the screens in this document (violet dashed outline = new or changed) · **Status:** Draft, for review

## 1. Problem

- **"Stop" replies don't unsubscribe.** "Unsubscribe as Text" is the default since 3 Sep 2025 and is used by 42,166 sequences that sent in the last 90 days. Its footer says "Reply 'Stop' if you'd prefer not to receive messages at this time."
  - In the last 90 days, 20,241 prospects in 1,597 accounts got a Do Not Contact outcome on their reply and are still subscribed.
  - 1,837 of them have already been added to or emailed from another sequence.
- **Early link clicks are ignored.** A click on the unsubscribe link within 90 seconds of sending is dropped, yet the prospect is shown "You will no longer receive emails from us."

## 2. What we're building

1. A reply asking to stop contact ("Stop", "remove me", "take me off your list") is marked Do Not Contact and unsubscribes the prospect, exactly as a link click does.
2. Every link click unsubscribes, at any time. The prospect sees "unsubscribed" only when it was saved.
3. A per-sequence setting adds everyone who unsubscribes to a Do Not Contact list the user picks; the Global Do Not Contact List is the default.

**Invariant:** once unsubscribed, the prospect is never emailed again by any sequence in the account.

## 3. Requirements

### 3.1 Sequence > Settings > Unsubscribe

![Settings, Unsubscribe card with the new row and its list select](screens/settings.png)

- New last row in the card: checkbox "When a prospect unsubscribes, add them to Do Not Contact list", then a short select of the account's Do Not Contact lists on its own line below, in the unsubscribe message select's style. No help text.
- The select defaults to the Global Do Not Contact List and can be changed to any other list. It is disabled while the checkbox is unticked.
- A screen reader reads the checkbox and the select together: "When a prospect unsubscribes, add them to Do Not Contact list, Global Do Not Contact List".
- If the chosen list is deleted, the sequence falls back to the Global Do Not Contact List. If that list no longer exists either, the select shows "Select a list" and Save asks for one while the checkbox is ticked.
- It stays clickable when "Include Unsubscribe Option in Emails" is off, because a reply can still unsubscribe.
- It covers unsubscribes from this sequence by reply, link or email header.

| ID | Case | Expected | P |
|---|---|---|---|
| A1 | New sequence | Checkbox checked | P0 |
| A2 | Sequence created before release | Checkbox unchecked | P0 |
| A3 | Turn "Include Unsubscribe Option in Emails" off | The new checkbox stays clickable and keeps its tick; a "Stop" reply still unsubscribes the prospect and adds them to the list | P1 |
| A4 | Untick, Save, reload | Still unticked | P0 |
| A5 | New sequence | Select shows "Global Do Not Contact List" | P0 |
| A6 | Pick "Current customers", Save, reload | Still "Current customers"; the next unsubscribe is added to that list only | P0 |
| A7 | Delete the chosen list in Settings > Do Not Contact List, reopen the sequence | Select shows "Global Do Not Contact List"; the next unsubscribe is added there | P1 |

### 3.2 Reply handling

![Unified Inbox after a "Stop" reply](screens/inbox.png)

- In Unified Inbox and the Prospects tab, production's existing Unsubscribed label and outcome Do Not Contact show. No new UI.

| ID | Case | Expected | P |
|---|---|---|---|
| R1 | Reply "Stop" | Unsubscribed in every sequence; pending emails removed; outcome Do Not Contact | P0 |
| R2 | Reply "STOP." / " stop " / "Remove me" | Same as R1 | P0 |
| R3 | Reply "Stop" above the quoted email and a signature | Same as R1 | P0 |
| R4 | Reply "Please stop by our booth on Friday" | Not unsubscribed | P0 |
| R5 | Reply "Stop using this address, use my other one" | Not unsubscribed | P0 |
| R6 | Custom unsubscribe message asks for "Cancel"; reply "Cancel" | Same as R1 | P1 |
| R9 | Reply "Please take me off your list going forward" | Same as R1 | P0 |
| R10 | Reply "Not interested, thanks" | Outcome Not Interested; not unsubscribed | P0 |
| R11 | Reply "Stop" in an account with reply labelling turned off | Same as R1 | P0 |
| R7 | After R1, add the prospect to another sequence | Refused by production's existing check ("Unsubscribed prospect") | P0 |

### 3.3 Unsubscribe link page (seen by the prospect)

![Link page, failed state](screens/link-failed.png)

| State | When | Content |
|---|---|---|
| Done | Link opened and the unsubscribe saved | Unchanged: "You will no longer receive emails from us. We're sorry to see you go." |
| Failed | The unsubscribe could not be saved | New: "We couldn't unsubscribe you." with a "Try again" button. No "Report spam" link in this state |

| ID | Case | Expected | P |
|---|---|---|---|
| L1 | One-step sequence, open the link 5 seconds after sending | Unsubscribed (read back: CRM status) | P0 |
| L2 | Multi-step sequence, same | Same as L1 | P0 |
| L3 | The save fails | Failed state, never Done | P0 |

### 3.4 Do Not Contact List

![Global Do Not Contact List with the auto-added entry](screens/dnc-list.png)

With the setting on, the email is added to the list chosen in 3.1.

| Unsubscribed by | Added By shows |
|---|---|
| Reply | Prospect via Unsubscribe (Reply) |
| Link | Prospect via Unsubscribe (Link) |
| Email header | Prospect via Unsubscribe (Email Header) |

No new list and no new columns.

| ID | Case | Expected | P |
|---|---|---|---|
| N1 | R1, setting on | Entry present in the chosen list, Added By "Prospect via Unsubscribe (Reply)" | P0 |
| N2 | R1, setting off | No entry | P0 |
| N3 | Delete the prospect, re-import, add to a sequence | Blocked by the list | P0 |

### 3.5 Prospect activity log

![Prospect activity after a "Stop" reply](screens/activity.png)

Existing log and icons; only these sentences change.

| Event | Sentence | Change |
|---|---|---|
| Unsubscribed by reply | Dana Whitfield has unsubscribed by replying "Stop" (the word is quoted when the reply is a single word; otherwise: Dana Whitfield has unsubscribed by replying) | Cause added to the existing "has unsubscribed" ([sentences.enum.ts L7](https://github.com/saleshandy/saleshandy-edge/blob/6e0becf3d594a1c16df6610b557d3131b66a7f50/src/logger/enums/sentences.enum.ts#L7)) |
| Unsubscribed by link | Dana Whitfield has unsubscribed by clicking the unsubscribe link | Cause added |
| Unsubscribed by email header | Dana Whitfield has unsubscribed using the unsubscribe option in their inbox | Cause added |
| Added by the setting | Dana Whitfield has been added to the Global Do Not Contact List (the chosen list's name) | New sentence; the list name links to that list's page in Settings > Do Not Contact List; existing Do Not Contact icon |

| ID | Case | Expected | P |
|---|---|---|---|
| G1 | After R1, setting on | Both the unsubscribe and the list entries show | P0 |
| G2 | After L1 | "has unsubscribed by clicking the unsubscribe link" | P1 |

## 4. Measurement and rollout

| Event | Properties |
|---|---|
| prospect_unsubscribed | source (reply, link, header, manual), sequence id, added_to_dnc, seconds since sent |
| prospect_replied_after_unsubscribe | hours since the reply unsubscribe |
| unsubscribe_page | state (done, failed) |

## 5. Change log

| Date | Version | Sections | What changed |
|---|---|---|---|
| 3 Dec 2026 | v1 ([cde0494](https://github.com/product-team-sh/prd-unsubscribe-handling/commit/cde0494)) | All | First version: a reply asking to stop contact unsubscribes the prospect; every link click unsubscribes; per-sequence setting adds prospects who unsubscribe to the Global Do Not Contact List; new activity log sentences |
| 3 Dec 2026 | v2 ([791e38c](https://github.com/product-team-sh/prd-unsubscribe-handling/commit/791e38c)) | 3.1 | Test A3 reworded: says the action, uses "clickable" instead of "enabled", and adds the outcome that a "Stop" reply still unsubscribes and adds to the list |
| 8 Dec 2026 | v3 ([a899cc8](https://github.com/product-team-sh/prd-unsubscribe-handling/commit/a899cc8)) | 2, 3.1, 3.4, 3.5 | The setting picks the list: a select next to the checkbox, default Global Do Not Contact List, any other list allowed; fallback when the chosen list is deleted; tests A5 to A7 |
| 14 Dec 2026 | v4 ([9e53122](https://github.com/product-team-sh/prd-unsubscribe-handling/commit/9e53122)) | 3.1, 3.3, 3.4, 3.5, old 4 | Label reads "When a prospect unsubscribes, add them to Do Not Contact list"; the list select moves to its own line, short, in the message select's style; failed link page drops "Report spam"; Added By reads "Prospect via Unsubscribe (Reply / Link / Email Header)"; activity sentence links the list name; Release blockers section removed |
