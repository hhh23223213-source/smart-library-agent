from pydantic import BaseModel, ConfigDict, Field


class CategoryCreate(BaseModel):
    name: str = Field(min_length=1, max_length=50, description="分类名称")
    description: str | None = Field(default=None, max_length=255)


class CategoryUpdate(BaseModel):
    """所有字段可选：只改传上来的那几个"""

    name: str | None = Field(default=None, min_length=1, max_length=50)
    description: str | None = Field(default=None, max_length=255)


class CategoryRead(BaseModel):
    id: int
    name: str
    description: str | None

    model_config = ConfigDict(from_attributes=True)