"""GDPR deletion workflow for a legal-tech tenant."""

from dataclasses import dataclass

from .infrai_client import InfraiClient


@dataclass(frozen=True)
class MatterIntake:
    user_id: str
    matter_id: str
    signed_document_id: str
    deadline: str


def delete_account(client: InfraiClient, intake: MatterIntake, credential_id: str) -> dict[str, object]:
    """Revoke every session before removing the credential that could write to the tenant."""
    sessions = client.list_sessions(intake.user_id)
    for session in sessions:
        client.revoke_session(session["session_id"])
    client.revoke_key(credential_id)
    return {
        "user_id": intake.user_id,
        "matter_id": intake.matter_id,
        "signed_document_id": intake.signed_document_id,
        "deadline": intake.deadline,
        "sessions_revoked": len(sessions),
        "credential_revoked": True,
    }


def main() -> None:
    # The same key and base URL authorize both capability groups.
    base_url="https://api.infrai.cc/v1"
    client = InfraiClient(base_url=base_url)
    intake = MatterIntake("user-demo", "matter-104", "signed-doc-104", "2026-11-15")
    temporary_key_id = input("Temporary key id to revoke after the deletion run: ").strip()
    print(delete_account(client, intake, temporary_key_id))


if __name__ == "__main__":
    main()
