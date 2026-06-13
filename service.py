from sqlalchemy.orm import Session, aliased
from database import SessionLocal
from sqlalchemy import and_, or_
from typing import *
from loguru import logger
from fastapi import Request, UploadFile, HTTPException, status
from fastapi.responses import RedirectResponse, StreamingResponse
import models, schemas
import boto3
import jwt
from datetime import datetime, timezone, date, time
import requests
import math
import os
import json
import random
import asyncio
from pathlib import Path
from dotenv import load_dotenv
from agents import (
    Agent,
    Runner,
    RunConfig,
    ModelSettings,
    InputGuardrail,
    OutputGuardrail,
)
import agent_session_store as store


load_dotenv()


def convert_to_datetime(date_string):
    if date_string is None:
        return datetime.now()
    if not date_string.strip():
        return datetime.now()
    if "T" in date_string:
        try:
            return datetime.fromisoformat(date_string.replace("Z", "+00:00"))
        except ValueError:
            date_part = date_string.split("T")[0]
            try:
                return datetime.strptime(date_part, "%Y-%m-%d")
            except ValueError:
                return datetime.now()
    else:
        # Try to determine format based on first segment
        parts = date_string.split("-")
        if len(parts[0]) == 4:
            # Likely YYYY-MM-DD format
            try:
                return datetime.strptime(date_string, "%Y-%m-%d")
            except ValueError:
                return datetime.now()

        # Try DD-MM-YYYY format
        try:
            return datetime.strptime(date_string, "%d-%m-%Y")
        except ValueError:
            return datetime.now()

        # Fallback: try YYYY-MM-DD if not already tried
        if len(parts[0]) != 4:
            try:
                return datetime.strptime(date_string, "%Y-%m-%d")
            except ValueError:
                return datetime.now()

        return datetime.now()


class SessionStoreAdapter:

    def load_session(self, session_id: str) -> dict:
        return store.load_session_memory(session_id)

    def save_session(self, session_id: str, data: dict) -> None:
        store.save_session_memory(session_id, data)


_memory_adapter = SessionStoreAdapter()


async def agent_create_session(body: str):
    """Start a new chat session."""
    meta = store.create_session(title=body, session_id=body)
    return meta


async def agent_get_history(session_id: str):
    """Return the human-readable message history for a session."""
    if not store.get_session(session_id):
        raise HTTPException(404, "Session not found")
    messages = store.get_chat_history(session_id)
    return {"session_id": session_id, "messages": messages}


async def _agent_generate_title(
    first_message: str, run_config: RunConfig, agent: Agent
) -> str:
    """Ask the LLM for a short 4-word session title from the first user message."""
    try:
        result = await asyncio.wait_for(
            Runner.run(
                agent,
                f"Give a 4-word title (no quotes, no punctuation) that summarises this message: {first_message[:300]}",
                run_config=run_config,
            ),
            timeout=15,
        )
        title = str(result.final_output).strip()[:60]
        return title if title else first_message[:40]
    except Exception:
        return first_message[:40]


async def get_platform_auth_package_mayson_sso_auth_login_google(
    request: Request,
    db: Session,
):

    # define client

    try:
        import httpx

        async def google_login():
            async with httpx.AsyncClient() as client:
                headers = {
                    "Authorization": "Bearer v4.public.eyJlbWFpbF9pZCI6ICJheXVzaHNvdGkwM0BnbWFpbC5jb20iLCAidXNlcl9pZCI6ICIxYjA3MmQ1ZjFkMGY0YWNhYWNmNmIxOWMxMGEyYWQwMSIsICJvcmdfaWQiOiAiTkEiLCAic3RhdGUiOiAic2lnbnVwIiwgInJvbGVfbmFtZSI6ICJOQSIsICJyb2xlX2lkIjogIk5BIiwgInBsYW5faWQiOiAiMTAxIiwgImFjY291bnRfdmVyaWZpZWQiOiAiMSIsICJhY2NvdW50X3N0YXR1cyI6ICIwIiwgInVzZXJfbmFtZSI6ICJBeXVzaFNvdGkiLCAic2lnbnVwX3F1ZXN0aW9uIjogMCwgInRva2VuX2xpbWl0IjogbnVsbCwgInRva2VuX3R5cGUiOiAiYWNjZXNzIiwgImV4cCI6IDE3ODE5NTMyNjAsICJleHBpcnlfdGltZSI6IDE3ODE5NTMyNjB98kqr403-UK7bM03ZteNCRmBt2_KngeidJgqHjgWrH_LEknOdmsxfolHO6qqbyLCaGI3DlzoML-F2yopYaGdIBQ",
                    "Content-Type": "application/json",
                }

                res = await client.get(
                    "https://cc1fbde45ead-in-south-01.mayson.dev/sigma/api/v1/sso/auth/google/login?collection_id=coll_acb74eb2710846cc9e6db3c6754602b8",
                    headers=headers,
                )

            res.raise_for_status()

            try:
                response_obj = dict(res.json())
                final_url = response_obj.get("value")
                return final_url
            except Exception as e:
                return f"https://mayson.dev/not-found?reason={str(e)}"

        return RedirectResponse(url=await google_login())
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"message": "success_response"},
    }
    return res


async def get_ghosting_cases(
    request: Request,
    db: Session,
):

    query = db.query(models.GhostingCases)

    ghosting_cases_all = query.all()
    ghosting_cases_all = (
        [new_data.to_dict() for new_data in ghosting_cases_all]
        if ghosting_cases_all
        else ghosting_cases_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"ghosting_cases_all": ghosting_cases_all},
    }
    return res


async def get_moderation_log(
    request: Request,
    db: Session,
):

    query = db.query(models.ModerationLog)

    moderation_log_all = query.all()
    moderation_log_all = (
        [new_data.to_dict() for new_data in moderation_log_all]
        if moderation_log_all
        else moderation_log_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"moderation_log_all": moderation_log_all},
    }
    return res


async def get_faq_items(
    request: Request,
    db: Session,
):

    query = db.query(models.FaqItems)

    faq_items_all = query.all()
    faq_items_all = (
        [new_data.to_dict() for new_data in faq_items_all]
        if faq_items_all
        else faq_items_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"faq_items_all": faq_items_all},
    }
    return res


async def get_stat_aggregates(
    request: Request,
    db: Session,
):

    query = db.query(models.StatAggregates)

    stat_aggregates_all = query.all()
    stat_aggregates_all = (
        [new_data.to_dict() for new_data in stat_aggregates_all]
        if stat_aggregates_all
        else stat_aggregates_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"stat_aggregates_all": stat_aggregates_all},
    }
    return res


async def get_timeline_milestones(
    request: Request,
    db: Session,
):

    query = db.query(models.TimelineMilestones)

    timeline_milestones_all = query.all()
    timeline_milestones_all = (
        [new_data.to_dict() for new_data in timeline_milestones_all]
        if timeline_milestones_all
        else timeline_milestones_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"timeline_milestones_all": timeline_milestones_all},
    }
    return res


async def get_timeline_milestones_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.TimelineMilestones)
    query = query.filter(and_(models.TimelineMilestones.id == id))

    timeline_milestones_one = query.first()

    timeline_milestones_one = (
        (
            timeline_milestones_one.to_dict()
            if hasattr(timeline_milestones_one, "to_dict")
            else vars(timeline_milestones_one)
        )
        if timeline_milestones_one
        else timeline_milestones_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"timeline_milestones_one": timeline_milestones_one},
    }
    return res


async def post_timeline_milestones(
    request: Request,
    db: Session,
    raw_data: schemas.PostTimelineMilestones,
):
    day_number: Union[int, float] = raw_data.day_number
    label: str = raw_data.label
    phase_state: str = raw_data.phase_state
    display_order: Union[int, float] = raw_data.display_order
    is_active: Union[int, float] = raw_data.is_active
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "label": label,
        "is_active": is_active,
        "day_number": day_number,
        "phase_state": phase_state,
        "created_at_dt": created_at_dt,
        "display_order": display_order,
    }
    new_timeline_milestones = models.TimelineMilestones(**record_to_be_added)
    db.add(new_timeline_milestones)
    db.commit()
    db.refresh(new_timeline_milestones)
    timeline_milestones_inserted_record = new_timeline_milestones.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "timeline_milestones_inserted_record": timeline_milestones_inserted_record
        },
    }
    return res


async def put_timeline_milestones_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutTimelineMilestonesId,
):
    id: str = raw_data.id
    day_number: Union[int, float] = raw_data.day_number
    label: str = raw_data.label
    phase_state: str = raw_data.phase_state
    display_order: Union[int, float] = raw_data.display_order
    is_active: Union[int, float] = raw_data.is_active
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.TimelineMilestones)
    query = query.filter(and_(models.TimelineMilestones.id == id))
    timeline_milestones_edited_record = query.first()

    if timeline_milestones_edited_record:
        for key, value in {
            "id": id,
            "label": label,
            "is_active": is_active,
            "day_number": day_number,
            "phase_state": phase_state,
            "created_at_dt": created_at_dt,
            "display_order": display_order,
        }.items():
            setattr(timeline_milestones_edited_record, key, value)

        db.commit()

        db.refresh(timeline_milestones_edited_record)

        timeline_milestones_edited_record = (
            timeline_milestones_edited_record.to_dict()
            if hasattr(timeline_milestones_edited_record, "to_dict")
            else vars(timeline_milestones_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "timeline_milestones_edited_record": timeline_milestones_edited_record
        },
    }
    return res


async def delete_timeline_milestones_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.TimelineMilestones)
    query = query.filter(and_(models.TimelineMilestones.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        timeline_milestones_deleted = record_to_delete.to_dict()
    else:
        timeline_milestones_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"timeline_milestones_deleted": timeline_milestones_deleted},
    }
    return res


async def get_users(
    request: Request,
    db: Session,
):

    query = db.query(models.Users)

    users_all = query.all()
    users_all = (
        [new_data.to_dict() for new_data in users_all] if users_all else users_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_all": users_all},
    }
    return res


async def get_users_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))

    users_one = query.first()

    users_one = (
        (users_one.to_dict() if hasattr(users_one, "to_dict") else vars(users_one))
        if users_one
        else users_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_one": users_one},
    }
    return res


async def post_users(
    request: Request,
    db: Session,
    raw_data: schemas.PostUsers,
):
    email: str = raw_data.email
    password: str = raw_data.password
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "email": email,
        "password": password,
        "created_at_dt": created_at_dt,
    }
    new_users = models.Users(**record_to_be_added)
    db.add(new_users)
    db.commit()
    db.refresh(new_users)
    users_inserted_record = new_users.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_inserted_record": users_inserted_record},
    }
    return res


async def put_users_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutUsersId,
):
    id: str = raw_data.id
    email: str = raw_data.email
    password: str = raw_data.password
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))
    users_edited_record = query.first()

    if users_edited_record:
        for key, value in {
            "id": id,
            "email": email,
            "password": password,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(users_edited_record, key, value)

        db.commit()

        db.refresh(users_edited_record)

        users_edited_record = (
            users_edited_record.to_dict()
            if hasattr(users_edited_record, "to_dict")
            else vars(users_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_edited_record": users_edited_record},
    }
    return res


async def delete_users_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        users_deleted = record_to_delete.to_dict()
    else:
        users_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_deleted": users_deleted},
    }
    return res


async def get_stat_aggregates_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.StatAggregates)
    query = query.filter(and_(models.StatAggregates.id == id))

    stat_aggregates_one = query.first()

    stat_aggregates_one = (
        (
            stat_aggregates_one.to_dict()
            if hasattr(stat_aggregates_one, "to_dict")
            else vars(stat_aggregates_one)
        )
        if stat_aggregates_one
        else stat_aggregates_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"stat_aggregates_one": stat_aggregates_one},
    }
    return res


async def post_stat_aggregates(
    request: Request,
    db: Session,
    raw_data: schemas.PostStatAggregates,
):
    stat_key: str = raw_data.stat_key
    stat_label: str = raw_data.stat_label
    stat_value: float = raw_data.stat_value
    display_prefix: str = raw_data.display_prefix
    display_suffix: str = raw_data.display_suffix
    display_order: Union[int, float] = raw_data.display_order
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "stat_key": stat_key,
        "stat_label": stat_label,
        "stat_value": stat_value,
        "display_order": display_order,
        "updated_at_dt": updated_at_dt,
        "display_prefix": display_prefix,
        "display_suffix": display_suffix,
    }
    new_stat_aggregates = models.StatAggregates(**record_to_be_added)
    db.add(new_stat_aggregates)
    db.commit()
    db.refresh(new_stat_aggregates)
    stat_aggregates_inserted_record = new_stat_aggregates.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"stat_aggregates_inserted_record": stat_aggregates_inserted_record},
    }
    return res


async def put_stat_aggregates_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutStatAggregatesId,
):
    id: str = raw_data.id
    stat_key: str = raw_data.stat_key
    stat_label: str = raw_data.stat_label
    stat_value: float = raw_data.stat_value
    display_prefix: str = raw_data.display_prefix
    display_suffix: str = raw_data.display_suffix
    display_order: Union[int, float] = raw_data.display_order
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.StatAggregates)
    query = query.filter(and_(models.StatAggregates.id == id))
    stat_aggregates_edited_record = query.first()

    if stat_aggregates_edited_record:
        for key, value in {
            "id": id,
            "stat_key": stat_key,
            "stat_label": stat_label,
            "stat_value": stat_value,
            "display_order": display_order,
            "updated_at_dt": updated_at_dt,
            "display_prefix": display_prefix,
            "display_suffix": display_suffix,
        }.items():
            setattr(stat_aggregates_edited_record, key, value)

        db.commit()

        db.refresh(stat_aggregates_edited_record)

        stat_aggregates_edited_record = (
            stat_aggregates_edited_record.to_dict()
            if hasattr(stat_aggregates_edited_record, "to_dict")
            else vars(stat_aggregates_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"stat_aggregates_edited_record": stat_aggregates_edited_record},
    }
    return res


async def delete_stat_aggregates_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.StatAggregates)
    query = query.filter(and_(models.StatAggregates.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        stat_aggregates_deleted = record_to_delete.to_dict()
    else:
        stat_aggregates_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"stat_aggregates_deleted": stat_aggregates_deleted},
    }
    return res


async def get_moderation_log_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.ModerationLog)
    query = query.filter(and_(models.ModerationLog.id == id))

    moderation_log_one = query.first()

    moderation_log_one = (
        (
            moderation_log_one.to_dict()
            if hasattr(moderation_log_one, "to_dict")
            else vars(moderation_log_one)
        )
        if moderation_log_one
        else moderation_log_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"moderation_log_one": moderation_log_one},
    }
    return res


async def post_moderation_log(
    request: Request,
    db: Session,
    raw_data: schemas.PostModerationLog,
):
    case_id: Union[int, float] = raw_data.case_id
    moderator_user_id: Union[int, float] = raw_data.moderator_user_id
    action: str = raw_data.action
    notes: str = raw_data.notes
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "notes": notes,
        "action": action,
        "case_id": case_id,
        "created_at_dt": created_at_dt,
        "moderator_user_id": moderator_user_id,
    }
    new_moderation_log = models.ModerationLog(**record_to_be_added)
    db.add(new_moderation_log)
    db.commit()
    db.refresh(new_moderation_log)
    moderation_log_inserted_record = new_moderation_log.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"moderation_log_inserted_record": moderation_log_inserted_record},
    }
    return res


async def put_moderation_log_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutModerationLogId,
):
    id: str = raw_data.id
    case_id: Union[int, float] = raw_data.case_id
    moderator_user_id: Union[int, float] = raw_data.moderator_user_id
    action: str = raw_data.action
    notes: str = raw_data.notes
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.ModerationLog)
    query = query.filter(and_(models.ModerationLog.id == id))
    moderation_log_edited_record = query.first()

    if moderation_log_edited_record:
        for key, value in {
            "id": id,
            "notes": notes,
            "action": action,
            "case_id": case_id,
            "created_at_dt": created_at_dt,
            "moderator_user_id": moderator_user_id,
        }.items():
            setattr(moderation_log_edited_record, key, value)

        db.commit()

        db.refresh(moderation_log_edited_record)

        moderation_log_edited_record = (
            moderation_log_edited_record.to_dict()
            if hasattr(moderation_log_edited_record, "to_dict")
            else vars(moderation_log_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"moderation_log_edited_record": moderation_log_edited_record},
    }
    return res


async def delete_moderation_log_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.ModerationLog)
    query = query.filter(and_(models.ModerationLog.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        moderation_log_deleted = record_to_delete.to_dict()
    else:
        moderation_log_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"moderation_log_deleted": moderation_log_deleted},
    }
    return res


async def get_platform_auth_package_mayson_sso_auth_callback(
    request: Request,
    db: Session,
):

    user_identity: str = "i"

    user_password: str = "top_secret_area_51"

    from passlib.hash import md5_crypt

    encrypt_pass = md5_crypt.hash(user_password)

    # get user email from request

    try:
        param_obj = dict(request.query_params)

        not_found_page = "https://mayson.dev/not-found"
        user_identity = param_obj.get(
            "user_email", "no-user-identity-received-from-backend"
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == user_identity))
    has_a_record = query.count() > 0

    if has_a_record:
        pass

    else:

        record_to_be_added = {"email": user_identity, "password": encrypt_pass}
        new_users = models.Users(**record_to_be_added)
        db.add(new_users)
        db.commit()
        db.refresh(new_users)
        post_user_record = new_users.to_dict()

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == user_identity))

    user_record = query.first()

    user_record = (
        (
            user_record.to_dict()
            if hasattr(user_record, "to_dict")
            else vars(user_record)
        )
        if user_record
        else user_record
    )

    import jwt
    from datetime import timezone

    secret_key = """_mLU2rVmgvrAGy9tR1WxdZ27JDRuGcaXlOOoGwJ9KyE="""
    bs_jwt_payload = {
        "exp": int(datetime.now(timezone.utc).timestamp() + 86400),
        "data": user_record,
    }

    generated_jwt = jwt.encode(bs_jwt_payload, secret_key, algorithm="HS256")

    # define client

    try:
        request_token = generated_jwt or "no-generated-jwt"
        request_provider = param_obj.get("provider", "no-provider-from-backend")
        final_url = f'{param_obj.get("frontend-redirect", not_found_page)}?token={request_token}&provider={request_provider}'

        return RedirectResponse(url=final_url)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"message": "success_response"},
    }
    return res


async def get_platform_auth_package_mayson_sso_auth_me(
    request: Request,
    db: Session,
):

    # get auth header

    try:
        auth_header = request.headers.get("authorization")
        auth_header = (
            auth_header[7:]
            if auth_header and auth_header.lower().startswith("bearer ")
            else auth_header
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    import jwt

    try:
        user_profile = jwt.decode(
            auth_header,
            """_mLU2rVmgvrAGy9tR1WxdZ27JDRuGcaXlOOoGwJ9KyE=""",
            algorithms=["HS256"],
        )
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Token has expired.")
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=401, detail="Invalid token.")

    # profile_data = user_profile["data"]

    try:
        profile_data = user_profile["data"]
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"user_profile": profile_data},
    }
    return res


async def get_case_evidence(
    request: Request,
    db: Session,
):

    query = db.query(models.CaseEvidence)

    case_evidence_all = query.all()
    case_evidence_all = (
        [new_data.to_dict() for new_data in case_evidence_all]
        if case_evidence_all
        else case_evidence_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"case_evidence_all": case_evidence_all},
    }
    return res


async def get_case_evidence_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.CaseEvidence)
    query = query.filter(and_(models.CaseEvidence.id == id))

    case_evidence_one = query.first()

    case_evidence_one = (
        (
            case_evidence_one.to_dict()
            if hasattr(case_evidence_one, "to_dict")
            else vars(case_evidence_one)
        )
        if case_evidence_one
        else case_evidence_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"case_evidence_one": case_evidence_one},
    }
    return res


async def post_case_evidence(
    request: Request,
    db: Session,
    raw_data: schemas.PostCaseEvidence,
):
    case_id: Union[int, float] = raw_data.case_id
    file_name: str = raw_data.file_name
    file_path: str = raw_data.file_path
    file_type: str = raw_data.file_type
    file_size_bytes: Union[int, float] = raw_data.file_size_bytes
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "case_id": case_id,
        "file_name": file_name,
        "file_path": file_path,
        "file_type": file_type,
        "created_at_dt": created_at_dt,
        "file_size_bytes": file_size_bytes,
    }
    new_case_evidence = models.CaseEvidence(**record_to_be_added)
    db.add(new_case_evidence)
    db.commit()
    db.refresh(new_case_evidence)
    case_evidence_inserted_record = new_case_evidence.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"case_evidence_inserted_record": case_evidence_inserted_record},
    }
    return res


async def put_case_evidence_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutCaseEvidenceId,
):
    id: str = raw_data.id
    case_id: Union[int, float] = raw_data.case_id
    file_name: str = raw_data.file_name
    file_path: str = raw_data.file_path
    file_type: str = raw_data.file_type
    file_size_bytes: Union[int, float] = raw_data.file_size_bytes
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.CaseEvidence)
    query = query.filter(and_(models.CaseEvidence.id == id))
    case_evidence_edited_record = query.first()

    if case_evidence_edited_record:
        for key, value in {
            "id": id,
            "case_id": case_id,
            "file_name": file_name,
            "file_path": file_path,
            "file_type": file_type,
            "created_at_dt": created_at_dt,
            "file_size_bytes": file_size_bytes,
        }.items():
            setattr(case_evidence_edited_record, key, value)

        db.commit()

        db.refresh(case_evidence_edited_record)

        case_evidence_edited_record = (
            case_evidence_edited_record.to_dict()
            if hasattr(case_evidence_edited_record, "to_dict")
            else vars(case_evidence_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"case_evidence_edited_record": case_evidence_edited_record},
    }
    return res


async def delete_case_evidence_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.CaseEvidence)
    query = query.filter(and_(models.CaseEvidence.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        case_evidence_deleted = record_to_delete.to_dict()
    else:
        case_evidence_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"case_evidence_deleted": case_evidence_deleted},
    }
    return res


async def post_platform_auth_package_mayson_auth_user_register(
    request: Request,
    db: Session,
    raw_data: schemas.PostPlatformAuthPackageMaysonAuthUserRegister,
):
    email: str = raw_data.email
    password: str = raw_data.password

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    existing_record = query.first()

    existing_record = (
        (
            existing_record.to_dict()
            if hasattr(existing_record, "to_dict")
            else vars(existing_record)
        )
        if existing_record
        else existing_record
    )

    if existing_record:

        raise HTTPException(status_code=400, detail="User already exists.")
    else:
        pass

    from passlib.hash import md5_crypt

    encrypt_pass = md5_crypt.hash(password)

    record_to_be_added = {"email": email, "password": encrypt_pass}
    new_users = models.Users(**record_to_be_added)
    db.add(new_users)
    db.commit()
    db.refresh(new_users)
    post_user_record = new_users.to_dict()

    res = {"status": 200, "message": "User registered successfully", "data": {}}
    return res


async def get_ghosting_cases_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.GhostingCases)
    query = query.filter(and_(models.GhostingCases.id == id))

    ghosting_cases_one = query.first()

    ghosting_cases_one = (
        (
            ghosting_cases_one.to_dict()
            if hasattr(ghosting_cases_one, "to_dict")
            else vars(ghosting_cases_one)
        )
        if ghosting_cases_one
        else ghosting_cases_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"ghosting_cases_one": ghosting_cases_one},
    }
    return res


async def post_ghosting_cases(
    request: Request,
    db: Session,
    raw_data: schemas.PostGhostingCases,
):
    user_id: Union[int, float] = raw_data.user_id
    submitter_name: str = raw_data.submitter_name
    submitter_role: str = raw_data.submitter_role
    company_name: str = raw_data.company_name
    company_email: str = raw_data.company_email
    role_hired_for: str = raw_data.role_hired_for
    city: str = raw_data.city
    industry: str = raw_data.industry
    estimated_cost_inr: float = raw_data.estimated_cost_inr
    days_lost: Union[int, float] = raw_data.days_lost
    what_happened: str = raw_data.what_happened
    status: str = raw_data.status
    is_verified: Union[int, float] = raw_data.is_verified
    case_reference: str = raw_data.case_reference
    published_quote: str = raw_data.published_quote
    linkedin_verified: Union[int, float] = raw_data.linkedin_verified
    gst_verified: Union[int, float] = raw_data.gst_verified
    moderated_at_dt: str = convert_to_datetime(raw_data.moderated_at_dt)
    published_at_dt: str = convert_to_datetime(raw_data.published_at_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "city": city,
        "status": status,
        "user_id": user_id,
        "industry": industry,
        "days_lost": days_lost,
        "is_verified": is_verified,
        "company_name": company_name,
        "gst_verified": gst_verified,
        "company_email": company_email,
        "created_at_dt": created_at_dt,
        "updated_at_dt": updated_at_dt,
        "what_happened": what_happened,
        "case_reference": case_reference,
        "role_hired_for": role_hired_for,
        "submitter_name": submitter_name,
        "submitter_role": submitter_role,
        "moderated_at_dt": moderated_at_dt,
        "published_at_dt": published_at_dt,
        "published_quote": published_quote,
        "linkedin_verified": linkedin_verified,
        "estimated_cost_inr": estimated_cost_inr,
    }
    new_ghosting_cases = models.GhostingCases(**record_to_be_added)
    db.add(new_ghosting_cases)
    db.commit()
    db.refresh(new_ghosting_cases)
    ghosting_cases_inserted_record = new_ghosting_cases.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"ghosting_cases_inserted_record": ghosting_cases_inserted_record},
    }
    return res


async def put_ghosting_cases_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutGhostingCasesId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    submitter_name: str = raw_data.submitter_name
    submitter_role: str = raw_data.submitter_role
    company_name: str = raw_data.company_name
    company_email: str = raw_data.company_email
    role_hired_for: str = raw_data.role_hired_for
    city: str = raw_data.city
    industry: str = raw_data.industry
    estimated_cost_inr: float = raw_data.estimated_cost_inr
    days_lost: Union[int, float] = raw_data.days_lost
    what_happened: str = raw_data.what_happened
    status: str = raw_data.status
    is_verified: Union[int, float] = raw_data.is_verified
    case_reference: str = raw_data.case_reference
    published_quote: str = raw_data.published_quote
    linkedin_verified: Union[int, float] = raw_data.linkedin_verified
    gst_verified: Union[int, float] = raw_data.gst_verified
    moderated_at_dt: str = convert_to_datetime(raw_data.moderated_at_dt)
    published_at_dt: str = convert_to_datetime(raw_data.published_at_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.GhostingCases)
    query = query.filter(and_(models.GhostingCases.id == id))
    ghosting_cases_edited_record = query.first()

    if ghosting_cases_edited_record:
        for key, value in {
            "id": id,
            "city": city,
            "status": status,
            "user_id": user_id,
            "industry": industry,
            "days_lost": days_lost,
            "is_verified": is_verified,
            "company_name": company_name,
            "gst_verified": gst_verified,
            "company_email": company_email,
            "created_at_dt": created_at_dt,
            "updated_at_dt": updated_at_dt,
            "what_happened": what_happened,
            "case_reference": case_reference,
            "role_hired_for": role_hired_for,
            "submitter_name": submitter_name,
            "submitter_role": submitter_role,
            "moderated_at_dt": moderated_at_dt,
            "published_at_dt": published_at_dt,
            "published_quote": published_quote,
            "linkedin_verified": linkedin_verified,
            "estimated_cost_inr": estimated_cost_inr,
        }.items():
            setattr(ghosting_cases_edited_record, key, value)

        db.commit()

        db.refresh(ghosting_cases_edited_record)

        ghosting_cases_edited_record = (
            ghosting_cases_edited_record.to_dict()
            if hasattr(ghosting_cases_edited_record, "to_dict")
            else vars(ghosting_cases_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"ghosting_cases_edited_record": ghosting_cases_edited_record},
    }
    return res


async def delete_ghosting_cases_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.GhostingCases)
    query = query.filter(and_(models.GhostingCases.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        ghosting_cases_deleted = record_to_delete.to_dict()
    else:
        ghosting_cases_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"ghosting_cases_deleted": ghosting_cases_deleted},
    }
    return res


async def post_platform_auth_package_mayson_auth_user_login(
    request: Request,
    db: Session,
    raw_data: schemas.PostPlatformAuthPackageMaysonAuthUserLogin,
):
    email: str = raw_data.email
    password: str = raw_data.password

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    oneRecord = query.first()

    oneRecord = (
        (oneRecord.to_dict() if hasattr(oneRecord, "to_dict") else vars(oneRecord))
        if oneRecord
        else oneRecord
    )

    if oneRecord:
        from passlib.hash import md5_crypt

        password_hash_mayson = oneRecord["password"]
        password_valid = md5_crypt.verify(password, password_hash_mayson)
        if password_valid:
            validated_password = True
        else:
            validated_password = False
    else:
        validated_password = False

    login_status: str = "Login initiated"

    if validated_password:

        login_status = "Login success"

    else:

        raise HTTPException(status_code=401, detail="Bad credentials.")

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    user_record = query.first()

    user_record = (
        (
            user_record.to_dict()
            if hasattr(user_record, "to_dict")
            else vars(user_record)
        )
        if user_record
        else user_record
    )

    import jwt
    from datetime import timezone

    secret_key = """_mLU2rVmgvrAGy9tR1WxdZ27JDRuGcaXlOOoGwJ9KyE="""
    bs_jwt_payload = {
        "exp": int(datetime.now(timezone.utc).timestamp() + 86400),
        "data": user_record,
    }

    generated_jwt = jwt.encode(bs_jwt_payload, secret_key, algorithm="HS256")

    login_status = "Login successful"

    res = {
        "status": 200,
        "message": "Login successful",
        "data": {"jwt": generated_jwt, "login_status": login_status},
    }
    return res


async def get_faq_items_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.FaqItems)
    query = query.filter(and_(models.FaqItems.id == id))

    faq_items_one = query.first()

    faq_items_one = (
        (
            faq_items_one.to_dict()
            if hasattr(faq_items_one, "to_dict")
            else vars(faq_items_one)
        )
        if faq_items_one
        else faq_items_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"faq_items_one": faq_items_one},
    }
    return res


async def post_faq_items(
    request: Request,
    db: Session,
    raw_data: schemas.PostFaqItems,
):
    question: str = raw_data.question
    answer: str = raw_data.answer
    category: str = raw_data.category
    display_order: Union[int, float] = raw_data.display_order
    is_default_open: Union[int, float] = raw_data.is_default_open
    is_active: Union[int, float] = raw_data.is_active
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "answer": answer,
        "category": category,
        "question": question,
        "is_active": is_active,
        "created_at_dt": created_at_dt,
        "display_order": display_order,
        "updated_at_dt": updated_at_dt,
        "is_default_open": is_default_open,
    }
    new_faq_items = models.FaqItems(**record_to_be_added)
    db.add(new_faq_items)
    db.commit()
    db.refresh(new_faq_items)
    faq_items_inserted_record = new_faq_items.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"faq_items_inserted_record": faq_items_inserted_record},
    }
    return res


async def put_faq_items_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutFaqItemsId,
):
    id: str = raw_data.id
    question: str = raw_data.question
    answer: str = raw_data.answer
    category: str = raw_data.category
    display_order: Union[int, float] = raw_data.display_order
    is_default_open: Union[int, float] = raw_data.is_default_open
    is_active: Union[int, float] = raw_data.is_active
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.FaqItems)
    query = query.filter(and_(models.FaqItems.id == id))
    faq_items_edited_record = query.first()

    if faq_items_edited_record:
        for key, value in {
            "id": id,
            "answer": answer,
            "category": category,
            "question": question,
            "is_active": is_active,
            "created_at_dt": created_at_dt,
            "display_order": display_order,
            "updated_at_dt": updated_at_dt,
            "is_default_open": is_default_open,
        }.items():
            setattr(faq_items_edited_record, key, value)

        db.commit()

        db.refresh(faq_items_edited_record)

        faq_items_edited_record = (
            faq_items_edited_record.to_dict()
            if hasattr(faq_items_edited_record, "to_dict")
            else vars(faq_items_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"faq_items_edited_record": faq_items_edited_record},
    }
    return res


async def delete_faq_items_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.FaqItems)
    query = query.filter(and_(models.FaqItems.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        faq_items_deleted = record_to_delete.to_dict()
    else:
        faq_items_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"faq_items_deleted": faq_items_deleted},
    }
    return res
