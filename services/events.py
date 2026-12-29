from datetime import datetime, timezone
from typing import Literal
from uuid import NAMESPACE_URL, UUID, uuid5

from pydantic import AwareDatetime, BaseModel, ConfigDict, Field

Topic = Literal[
    "study.received",
    "study.validated",
    "study.rejected",
    "inference.requested",
    "inference.completed",
    "inference.failed",
    "study.status.changed",
    "pipeline.alerts",
]
TOPICS = [
    "study.received",
    "study.validated",
    "study.rejected",
    "inference.requested",
    "inference.completed",
    "inference.failed",
    "study.status.changed",
    "pipeline.alerts",
]


def now():
    stamp = datetime.now(timezone.utc)
    return stamp.replace(microsecond=stamp.microsecond // 1000 * 1000)


class Event(BaseModel):
    model_config = ConfigDict(extra="forbid")
    schema_version: Literal[1] = 1
    event_id: UUID
    correlation_id: UUID
    trace_id: UUID
    study_id: str = Field(pattern=r"^[a-f0-9]{64}$")
    instance_id: str = Field(pattern=r"^[a-f0-9-]{40,64}$")
    event_type: Topic
    modality: Literal["DX", "CR"]
    event_time: AwareDatetime
    received_at: AwareDatetime
    model_version: str | None = None
    archive_key: str | None = Field(default=None, pattern=r"^dicom/[a-f0-9]{64}\.dcm$")
    retry_count: int | None = Field(default=None, ge=0)
    score_target: str | None = None
    score: float | None = Field(default=None, ge=0, le=1)
    duration_ms: float | None = Field(default=None, ge=0)
    error_code: str | None = None

    def transition(self, topic: Topic, **updates):
        return Event.model_validate(
            {
                **self.model_dump(),
                "event_id": uuid5(
                    NAMESPACE_URL,
                    f"{self.correlation_id}:{topic}:{updates.get('model_version', '')}",
                ),
                "event_type": topic,
                "event_time": now(),
                **updates,
            }
        )
