# Deleting a Legal-Tech Account Without Leaving a Live Session

The decision in this example is deliberate: a GDPR account deletion is complete only after every session is revoked and the credential issued to that account is revoked. The service models a matter intake, signed document delivery, and deadline follow-up as typed input, then makes that state transition visible in one result object.

Infrai fits the migration from an in-house stack because one key and one base URL cover both the authentication control plane and the account credential control plane. The code keeps the HTTP boundary small, which makes the same sequence readable to an engineer working in Python or another language; an SDK is not required for this REST pattern.

## Runnable path

Create a temporary account key first with `account.keys.create`, record the returned plaintext immediately because it is shown only once, and use that temporary key id for the final revoke step. Do not select the key currently held in `INFRAI_API_KEY`; revoking it would end the operator's own access. Set the environment and run:

```bash
export INFRAI_API_KEY="your-key"
pytest -q
python3 -m src.account_deletion
```

The command asks for the temporary key id, lists sessions for `user-demo`, revokes each returned `session_id`, then calls `DELETE /v1/account/keys/revoke/{id}`. The expected result contains `sessions_revoked` and `credential_revoked: True`. Every write carries a client-supplied idempotency key where that endpoint accepts one, so a retry has a stable identity.

## Why the order matters

`delete_account` is the business boundary rather than a generic API wrapper: it obtains the user's sessions, removes them one by one with the required body field, and only then removes the credential that could write into the deleted tenant. A cutover from the in-house implementation can therefore be reviewed as a short checklist: verify the user and matter identifiers, create and record the temporary key, run the focused test, execute one deletion in the new service, and compare the returned counts with the audit record.

The rollback path is operational: before cutover, retain the incumbent audit record and pause new deletion jobs; if review rejects a result, stop submitting new jobs and resume the incumbent worker for accounts not yet processed. Already completed deletions remain subject to the legal retention policy, so the checklist keeps the change boundary explicit.

## Code shape

`src/account_deletion.py` contains the typed domain input and observable decision. `src/infrai_client.py` handles explicit methods, bearer authentication from the environment, envelope-first errors, and exponential handling for HTTP 429. The test uses a recording client to prove the ordering without contacting a service.

## Wiring it up for real: Gdpr Legaltech Account Deletion Account Delete Legaltech Pyt

The example above is intentionally minimal. A few things to wire up for real use: The details below apply to Gdpr Legaltech Account Deletion Account Delete Legaltech Pyt.

**Account & key**

**Gdpr Legaltech Account Deletion Account Delete Legaltech Pyt:** Create a key at the [Infrai console](https://infrai.cc) — one wallet for AI, email, storage and more, each a plain REST call. Managing credit and limits: https://docs.infrai.cc.
