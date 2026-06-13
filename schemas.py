from pydantic import BaseModel,Field,field_validator

import datetime

import uuid

from typing import Any, Dict, List,Optional,Tuple,Union

import re

class CaseEvidence(BaseModel):
    case_id: int
    file_name: str
    file_path: str
    file_type: Optional[str]=None
    file_size_bytes: Optional[Union[int, float]]=None
    created_at_dt: Any


class ReadCaseEvidence(BaseModel):
    case_id: int
    file_name: str
    file_path: str
    file_type: Optional[str]=None
    file_size_bytes: Optional[Union[int, float]]=None
    created_at_dt: Any
    class Config:
        from_attributes = True


class FaqItems(BaseModel):
    question: str
    answer: str
    category: str
    display_order: int
    is_default_open: int
    is_active: int
    created_at_dt: Any
    updated_at_dt: Optional[Any]=None


class ReadFaqItems(BaseModel):
    question: str
    answer: str
    category: str
    display_order: int
    is_default_open: int
    is_active: int
    created_at_dt: Any
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class GhostingCases(BaseModel):
    user_id: Optional[Union[int, float]]=None
    submitter_name: str
    submitter_role: str
    company_name: str
    company_email: str
    role_hired_for: str
    city: str
    industry: str
    estimated_cost_inr: Optional[float]=None
    days_lost: Optional[Union[int, float]]=None
    what_happened: str
    status: str
    is_verified: int
    case_reference: Optional[str]=None
    published_quote: Optional[str]=None
    linkedin_verified: int
    gst_verified: int
    moderated_at_dt: Optional[Any]=None
    published_at_dt: Optional[Any]=None
    created_at_dt: Any
    updated_at_dt: Optional[Any]=None


class ReadGhostingCases(BaseModel):
    user_id: Optional[Union[int, float]]=None
    submitter_name: str
    submitter_role: str
    company_name: str
    company_email: str
    role_hired_for: str
    city: str
    industry: str
    estimated_cost_inr: Optional[float]=None
    days_lost: Optional[Union[int, float]]=None
    what_happened: str
    status: str
    is_verified: int
    case_reference: Optional[str]=None
    published_quote: Optional[str]=None
    linkedin_verified: int
    gst_verified: int
    moderated_at_dt: Optional[Any]=None
    published_at_dt: Optional[Any]=None
    created_at_dt: Any
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class ModerationLog(BaseModel):
    case_id: int
    moderator_user_id: Optional[Union[int, float]]=None
    action: str
    notes: Optional[str]=None
    created_at_dt: Any


class ReadModerationLog(BaseModel):
    case_id: int
    moderator_user_id: Optional[Union[int, float]]=None
    action: str
    notes: Optional[str]=None
    created_at_dt: Any
    class Config:
        from_attributes = True


class StatAggregates(BaseModel):
    stat_key: str
    stat_label: str
    stat_value: float
    display_prefix: Optional[str]=None
    display_suffix: Optional[str]=None
    display_order: int
    updated_at_dt: Optional[Any]=None


class ReadStatAggregates(BaseModel):
    stat_key: str
    stat_label: str
    stat_value: float
    display_prefix: Optional[str]=None
    display_suffix: Optional[str]=None
    display_order: int
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class TimelineMilestones(BaseModel):
    day_number: int
    label: str
    phase_state: str
    display_order: int
    is_active: int
    created_at_dt: Any


class ReadTimelineMilestones(BaseModel):
    day_number: int
    label: str
    phase_state: str
    display_order: int
    is_active: int
    created_at_dt: Any
    class Config:
        from_attributes = True


class Users(BaseModel):
    email: str
    password: str
    created_at_dt: Optional[Any]=None


class ReadUsers(BaseModel):
    email: str
    password: str
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True




class PostTimelineMilestones(BaseModel):
    day_number: Union[int, float] = Field(...)
    label: str = Field(..., max_length=100)
    phase_state: str = Field(..., max_length=20)
    display_order: Union[int, float] = Field(...)
    is_active: Union[int, float] = Field(...)
    created_at_dt: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



class PutTimelineMilestonesId(BaseModel):
    id: str = Field(..., max_length=100)
    day_number: Union[int, float] = Field(...)
    label: str = Field(..., max_length=100)
    phase_state: str = Field(..., max_length=20)
    display_order: Union[int, float] = Field(...)
    is_active: Union[int, float] = Field(...)
    created_at_dt: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



class PostUsers(BaseModel):
    email: str = Field(..., max_length=255)
    password: str = Field(..., max_length=255)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutUsersId(BaseModel):
    id: str = Field(..., max_length=100)
    email: str = Field(..., max_length=255)
    password: str = Field(..., max_length=255)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostStatAggregates(BaseModel):
    stat_key: str = Field(..., max_length=100)
    stat_label: str = Field(..., max_length=150)
    stat_value: Any = Field(...)
    display_prefix: Optional[str]=None
    display_suffix: Optional[str]=None
    display_order: Union[int, float] = Field(...)
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutStatAggregatesId(BaseModel):
    id: str = Field(..., max_length=100)
    stat_key: str = Field(..., max_length=100)
    stat_label: str = Field(..., max_length=150)
    stat_value: Any = Field(...)
    display_prefix: Optional[str]=None
    display_suffix: Optional[str]=None
    display_order: Union[int, float] = Field(...)
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostModerationLog(BaseModel):
    case_id: Union[int, float] = Field(...)
    moderator_user_id: Optional[Union[int, float]]=None
    action: str = Field(..., max_length=50)
    notes: Optional[str]=None
    created_at_dt: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



class PutModerationLogId(BaseModel):
    id: str = Field(..., max_length=100)
    case_id: Union[int, float] = Field(...)
    moderator_user_id: Optional[Union[int, float]]=None
    action: str = Field(..., max_length=50)
    notes: Optional[str]=None
    created_at_dt: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



class PostCaseEvidence(BaseModel):
    case_id: int = Field(...)
    file_name: str = Field(..., max_length=255)
    file_path: str = Field(..., max_length=100)
    file_type: Optional[str]=None
    file_size_bytes: Optional[int]=None
    created_at_dt: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



class PutCaseEvidenceId(BaseModel):
    id: str = Field(..., max_length=100)
    case_id: Union[int, float] = Field(...)
    file_name: str = Field(..., max_length=255)
    file_path: str = Field(..., max_length=100)
    file_type: Optional[str]=None
    file_size_bytes: Optional[Union[int, float]]=None
    created_at_dt: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



class PostPlatformAuthPackageMaysonAuthUserRegister(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



class PostGhostingCases(BaseModel):
    user_id: Optional[Union[int, float]]=None
    submitter_name: str = Field(..., max_length=100)
    submitter_role: str = Field(..., max_length=100)
    company_name: str = Field(..., max_length=150)
    company_email: str = Field(..., max_length=255)
    role_hired_for: str = Field(..., max_length=150)
    city: str = Field(..., max_length=100)
    industry: str = Field(..., max_length=100)
    estimated_cost_inr: Optional[Any]=None
    days_lost: Optional[Union[int, float]]=None
    what_happened: str = Field(..., max_length=100)
    status: str = Field(..., max_length=20)
    is_verified: Union[int, float] = Field(...)
    case_reference: Optional[str]=None
    published_quote: Optional[str]=None
    linkedin_verified: Union[int, float] = Field(...)
    gst_verified: Union[int, float] = Field(...)
    moderated_at_dt: Optional[str]=None
    published_at_dt: Optional[str]=None
    created_at_dt: str = Field(..., max_length=100)
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutGhostingCasesId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Optional[Union[int, float]]=None
    submitter_name: str = Field(..., max_length=100)
    submitter_role: str = Field(..., max_length=100)
    company_name: str = Field(..., max_length=150)
    company_email: str = Field(..., max_length=255)
    role_hired_for: str = Field(..., max_length=150)
    city: str = Field(..., max_length=100)
    industry: str = Field(..., max_length=100)
    estimated_cost_inr: Optional[Any]=None
    days_lost: Optional[Union[int, float]]=None
    what_happened: str = Field(..., max_length=100)
    status: str = Field(..., max_length=20)
    is_verified: Union[int, float] = Field(...)
    case_reference: Optional[str]=None
    published_quote: Optional[str]=None
    linkedin_verified: Union[int, float] = Field(...)
    gst_verified: Union[int, float] = Field(...)
    moderated_at_dt: Optional[str]=None
    published_at_dt: Optional[str]=None
    created_at_dt: str = Field(..., max_length=100)
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostPlatformAuthPackageMaysonAuthUserLogin(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



class PostFaqItems(BaseModel):
    question: str = Field(..., max_length=100)
    answer: str = Field(..., max_length=100)
    category: str = Field(..., max_length=50)
    display_order: Union[int, float] = Field(...)
    is_default_open: Union[int, float] = Field(...)
    is_active: Union[int, float] = Field(...)
    created_at_dt: str = Field(..., max_length=100)
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutFaqItemsId(BaseModel):
    id: str = Field(..., max_length=100)
    question: str = Field(..., max_length=100)
    answer: str = Field(..., max_length=100)
    category: str = Field(..., max_length=50)
    display_order: Union[int, float] = Field(...)
    is_default_open: Union[int, float] = Field(...)
    is_active: Union[int, float] = Field(...)
    created_at_dt: str = Field(..., max_length=100)
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



# Query Parameter Validation Schemas

class GetTimelineMilestonesIdQueryParams(BaseModel):
    """Query parameter validation for get_timeline_milestones_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteTimelineMilestonesIdQueryParams(BaseModel):
    """Query parameter validation for delete_timeline_milestones_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetUsersIdQueryParams(BaseModel):
    """Query parameter validation for get_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteUsersIdQueryParams(BaseModel):
    """Query parameter validation for delete_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetStatAggregatesIdQueryParams(BaseModel):
    """Query parameter validation for get_stat_aggregates_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteStatAggregatesIdQueryParams(BaseModel):
    """Query parameter validation for delete_stat_aggregates_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetModerationLogIdQueryParams(BaseModel):
    """Query parameter validation for get_moderation_log_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteModerationLogIdQueryParams(BaseModel):
    """Query parameter validation for delete_moderation_log_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetCaseEvidenceIdQueryParams(BaseModel):
    """Query parameter validation for get_case_evidence_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteCaseEvidenceIdQueryParams(BaseModel):
    """Query parameter validation for delete_case_evidence_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetGhostingCasesIdQueryParams(BaseModel):
    """Query parameter validation for get_ghosting_cases_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteGhostingCasesIdQueryParams(BaseModel):
    """Query parameter validation for delete_ghosting_cases_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetFaqItemsIdQueryParams(BaseModel):
    """Query parameter validation for get_faq_items_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteFaqItemsIdQueryParams(BaseModel):
    """Query parameter validation for delete_faq_items_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True
