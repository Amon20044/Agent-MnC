# Guards and telemetry

Two things that are easy to get almost right. `templates/gate.tsx` and `templates/telemetry.ts` are working starts.

## Guarded screens

The server decides. The screen only chooses what to show.

- Check permission on the server for every request (`mnc-backend-api`). A hidden button protects nothing.
- One gate at the route, not a check in each component. It has five answers: checking, signed out, no access, could not check, allowed.
- **Closed by default.** Unknown is not allowed. While checking, show the loading outline, never a flash of the page. If the check fails, say so and offer another try.
- Do not load the data or the code of a guarded screen before the answer is yes.
- Signed out: go to sign-in and come back after. Accept only a path on your own site as the way back, or the link becomes a trap.
- No access: say who can give it. Do not send them to sign-in, or they go in circles.
- Keep the session in an `HttpOnly`, `Secure`, `SameSite` cookie. Not in `localStorage`, where any script on the page can read it.
- A session that ends while someone types: ask for sign-in on top of the page and keep what they wrote.
- Signing out clears saved data on the device, in every open tab.
- A shortcut for local work is allowed only when the production build refuses to start with it.
- Test each guarded route three ways: signed out, wrong role, right role.

More: OWASP cheat sheets on [authentication](https://cheatsheetseries.owasp.org/cheatsheets/Authentication_Cheat_Sheet.html), [sessions](https://cheatsheetseries.owasp.org/cheatsheets/Session_Management_Cheat_Sheet.html) and [authorization](https://cheatsheetseries.owasp.org/cheatsheets/Authorization_Cheat_Sheet.html). Then run `mnc-security`.

## Telemetry

Analytics, session replay, error reports and browser tracing follow the same rules.

1. **Off unless told.** It runs only when its env flag is exactly `true`. A missing flag, an empty one or `1` means off. When it is off, the vendor's code is not even downloaded.
2. **A kill switch that wins over everything.** A small file on your own server, read at start and again while the page is open. It works without a new build. If it cannot be read, telemetry stays off.
3. **The person's choice counts.** Respect a "no" in the product and the browser's Global Privacy Control signal.
4. **A typed list of allowed events.** Each event has a name and a few fields, and each field has a short list of allowed values, a yes or no, or a number in a range. No free text. Anything else is dropped, in types and at run time.
5. **Everything is masked.** Automatic capture is off. If replay is allowed at all, all text, inputs and pictures are hidden. Send the route's pattern (`/orders/:id`), never the real address, its search part or the page title.
6. **Never health or personal data.** No names, emails, phone numbers, addresses, record numbers, health details, messages or search words. Not in events, error texts, trace attributes or user IDs either. If a question needs that data, it is not a job for analytics.
7. **The server too.** Traces carry no request bodies, query values or headers with secrets. Use the same flag and the same switch.
8. **Test that it is quiet.** With the flag off: no request, no script, no cookie. With the switch off while running: nothing more is sent. An event outside the list is dropped.
9. Before you add a vendor, get a yes to it, to the exact list of events, and to where the data is stored. Laws on health and personal data differ by country; ask the person responsible.
