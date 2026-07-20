from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict, EmailStr, computed_field


class UserRead(BaseModel):
    """Full user profile — returned to the authenticated user themselves."""
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    username: str
    email: EmailStr
    first_name: str | None = None
    last_name: str | None = None
    bio: str | None = None
    phone_number: str | None = None
    status_text: str | None = None
    public_key: str | None = None
    avatar_url: str | None = None
    is_active: bool
    is_verified: bool = False
    is_online: bool = False
    last_seen: datetime 
    created_at: datetime
    updated_at: datetime

    @computed_field
    @property
    def display_name(self) -> str:
        parts = []
        if self.first_name:
            parts.append(self.first_name)
        if self.last_name:
            parts.append(self.last_name)
        return " ".join(parts).strip() or self.username


class UpdateProfileRequest(BaseModel):
    """Fields the user can update on their own profile."""
    first_name: str | None = None
    last_name: str | None = None
    username: str | None = None
    bio: str | None = None
    phone_number: str | None = None
    status_text: str | None = None
    public_key: str | None = None


class UserPublic(BaseModel):
    """Minimal user info returned in search results / chat participants."""
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    username: str
    first_name: str | None = None
    last_name: str | None = None
    avatar_url: str | None = None
    bio: str | None = None
    status_text: str | None = None
    last_seen: datetime | None = None
    is_active: bool
    is_online: bool = False

    @computed_field
    @property
    def display_name(self) -> str:
        parts = []
        if self.first_name:
            parts.append(self.first_name)
        if self.last_name:
            parts.append(self.last_name)
        return " ".join(parts).strip() or self.username