import uuid

from .models import AuditLog


def log_audit(actor, action: str, target: str, details=None, request_id: str | None = None):
    AuditLog.objects.create(
        actor=actor,
        action=action,
        target=target,
        details=details or {},
        request_id=request_id or str(uuid.uuid4()),
    )
