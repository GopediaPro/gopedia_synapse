from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any
from datetime import datetime


class OutlineUser(BaseModel):
    id: str
    name: str
    avatar_url: Optional[str] = Field(alias="avatarUrl")
    email: str
    role: str
    is_suspended: bool = Field(alias="isSuspended")
    last_active_at: datetime = Field(alias="lastActiveAt")
    created_at: datetime = Field(alias="createdAt")


class OutlineDocumentRequest(BaseModel):
    title: str
    text: str = ""
    collection_id: str = Field(alias="collectionId")
    parent_document_id: Optional[str] = Field(None, alias="parentDocumentId")
    template_id: Optional[str] = Field(None, alias="templateId")
    template: bool = False
    publish: bool = True
    
    class Config:
        populate_by_name = True


class OutlineDocument(BaseModel):
    id: str
    collection_id: str = Field(alias="collectionId")
    parent_document_id: Optional[str] = Field(None, alias="parentDocumentId")
    title: str
    full_width: bool = Field(alias="fullWidth")
    emoji: Optional[str] = None
    text: str
    url_id: str = Field(alias="urlId")
    collaborators: List[OutlineUser]
    pinned: bool
    template: bool
    template_id: Optional[str] = Field(None, alias="templateId")
    revision: int
    created_at: datetime = Field(alias="createdAt")
    created_by: OutlineUser = Field(alias="createdBy")
    updated_at: datetime = Field(alias="updatedAt")
    updated_by: OutlineUser = Field(alias="updatedBy")
    published_at: Optional[datetime] = Field(None, alias="publishedAt")
    archived_at: Optional[datetime] = Field(None, alias="archivedAt")
    deleted_at: Optional[datetime] = Field(None, alias="deletedAt")
    
    class Config:
        populate_by_name = True


class OutlineDocumentResponse(BaseModel):
    data: OutlineDocument
    policies: List[Dict[str, Any]]


class OutlineCreateDocumentRequest(BaseModel):
    github_type: str  # "issue" or "pull_request"
    github_id: int
    title: str
    content: str
    collection_id: Optional[str] = None


class OutlineCreateDocumentResponse(BaseModel):
    success: bool
    message: str
    document_id: Optional[str] = None
    document_url: Optional[str] = None
    errors: List[str] = []
