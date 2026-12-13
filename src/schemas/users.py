from pydantic import BaseModel, ConfigDict, EmailStr, Field, computed_field

from src.models.users import UserRole


class UserBase(BaseModel):
    email: EmailStr = Field(max_length=255)
    first_name: str | None = Field(default=None, max_length=255)
    last_name: str | None = Field(default=None, max_length=255)

    model_config = ConfigDict(from_attributes=True)


class UserCreate(UserBase):
    role: UserRole = UserRole.user
    is_active: bool = True
    password: str = Field(min_length=8, max_length=40)


class UserUpdate(BaseModel):
    email: EmailStr | None = Field(default=None, max_length=255)
    first_name: str | None = Field(default=None, max_length=255)
    last_name: str | None = Field(default=None, max_length=255)
    role: UserRole | None = None
    is_active: bool | None = None
    password: str | None = Field(default=None, min_length=8, max_length=40)


class UserUpdateMe(BaseModel):
    email: EmailStr | None = Field(default=None, max_length=255)
    first_name: str | None = Field(default=None, max_length=255)
    last_name: str | None = Field(default=None, max_length=255)
    password: str | None = Field(default=None, min_length=8, max_length=40)


class UserPublic(UserBase):
    id: int = Field(examples=[1])
    role: UserRole = Field(examples=[UserRole.user])
    is_active: bool = Field(examples=[True])

    @computed_field(examples=["Ali Rezaei"])
    @property
    def full_name(self) -> str | None:
        name = " ".join(part for part in (self.first_name, self.last_name) if part)
        return name or None
