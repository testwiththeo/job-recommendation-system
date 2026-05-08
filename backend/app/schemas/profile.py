from pydantic import BaseModel


class ProfileBase(BaseModel):
    full_name: str | None = None
    skills_text: str | None = None
    bio: str | None = None
    phone: str | None = None


class ProfileCreateRequest(ProfileBase):
    pass


class ProfileUpdateRequest(ProfileBase):
    pass


class ProfileResponse(ProfileBase):
    id: int
    user_id: int

    model_config = {"from_attributes": True}
