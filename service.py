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
    if isinstance(date_string, datetime):
        return date_string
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


async def get_doubts(
    request: Request,
    db: Session,
):

    query = db.query(models.Doubts)

    doubts_all = query.all()
    doubts_all = (
        [new_data.to_dict() for new_data in doubts_all] if doubts_all else doubts_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"doubts_all": doubts_all},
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


async def get_notes(
    request: Request,
    db: Session,
):

    query = db.query(models.Notes)

    notes_all = query.all()
    notes_all = (
        [new_data.to_dict() for new_data in notes_all] if notes_all else notes_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"notes_all": notes_all},
    }
    return res


async def get_profiles(
    request: Request,
    db: Session,
):

    query = db.query(models.Profiles)

    profiles_all = query.all()
    profiles_all = (
        [new_data.to_dict() for new_data in profiles_all]
        if profiles_all
        else profiles_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"profiles_all": profiles_all},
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

    secret_key = """PI6_IzF_wWftKAYDyfsE3qVUweNZGaga8p7ntvXbiCA="""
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
                    "Authorization": "Bearer v4.public.eyJlbWFpbF9pZCI6ICJwYW5rYWouY3JjbEBnbWFpbC5jb20iLCAidXNlcl9pZCI6ICJjMGUzODc3OWQ5MDQ0YjQ1OTEzNGM3NTFlYWU3ZDVkNCIsICJvcmdfaWQiOiAiTkEiLCAic3RhdGUiOiAic2lnbnVwIiwgInJvbGVfbmFtZSI6ICJOQSIsICJyb2xlX2lkIjogIk5BIiwgInBsYW5faWQiOiAiMTAxIiwgImFjY291bnRfdmVyaWZpZWQiOiAiMSIsICJhY2NvdW50X3N0YXR1cyI6ICIwIiwgInVzZXJfbmFtZSI6ICJQYW5rYWpTaW5naCIsICJzaWdudXBfcXVlc3Rpb24iOiAzLCAidG9rZW5fbGltaXQiOiBudWxsLCAidG9rZW5fdHlwZSI6ICJhY2Nlc3MiLCAiZXhwIjogMTc4MzA2MjI5OSwgImV4cGlyeV90aW1lIjogMTc4MzA2MjI5OX3CKMF-kz3arg3x5UqIMfqJSvIiIpsr7A7ogApnbuXKL3Y5qvAfxg3jIU3CUKH2PLk08-oNqdVt3VCeGK2VcZcD",
                    "Content-Type": "application/json",
                }

                res = await client.get(
                    "https://cc1fbde45ead-in-south-01.mayson.dev/sigma/api/v1/sso/auth/google/login?collection_id=coll_e99c3ae44f6e4d1dbeb3bf268356d3af",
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

    secret_key = """PI6_IzF_wWftKAYDyfsE3qVUweNZGaga8p7ntvXbiCA="""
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


async def get_question_attempts(
    request: Request,
    db: Session,
):

    query = db.query(models.QuestionAttempts)

    question_attempts_all = query.all()
    question_attempts_all = (
        [new_data.to_dict() for new_data in question_attempts_all]
        if question_attempts_all
        else question_attempts_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"question_attempts_all": question_attempts_all},
    }
    return res


async def get_question_attempts_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.QuestionAttempts)
    query = query.filter(and_(models.QuestionAttempts.id == id))

    question_attempts_one = query.first()

    question_attempts_one = (
        (
            question_attempts_one.to_dict()
            if hasattr(question_attempts_one, "to_dict")
            else vars(question_attempts_one)
        )
        if question_attempts_one
        else question_attempts_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"question_attempts_one": question_attempts_one},
    }
    return res


async def post_question_attempts(
    request: Request,
    db: Session,
    raw_data: schemas.PostQuestionAttempts,
):
    user_id: Union[int, float] = raw_data.user_id
    question_id: Union[int, float] = raw_data.question_id
    selected_answer: str = raw_data.selected_answer
    is_correct: Union[int, float] = raw_data.is_correct
    attempted_at_dt: str = convert_to_datetime(raw_data.attempted_at_dt)

    record_to_be_added = {
        "user_id": user_id,
        "is_correct": is_correct,
        "question_id": question_id,
        "attempted_at_dt": attempted_at_dt,
        "selected_answer": selected_answer,
    }
    new_question_attempts = models.QuestionAttempts(**record_to_be_added)
    db.add(new_question_attempts)
    db.commit()
    db.refresh(new_question_attempts)
    question_attempts_inserted_record = new_question_attempts.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "question_attempts_inserted_record": question_attempts_inserted_record
        },
    }
    return res


async def get_notes_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Notes)
    query = query.filter(and_(models.Notes.id == id))

    notes_one = query.first()

    notes_one = (
        (notes_one.to_dict() if hasattr(notes_one, "to_dict") else vars(notes_one))
        if notes_one
        else notes_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"notes_one": notes_one},
    }
    return res


async def post_notes(
    request: Request,
    db: Session,
    raw_data: schemas.PostNotes,
):
    user_id: Union[int, float] = raw_data.user_id
    title: str = raw_data.title
    content: str = raw_data.content
    subject_tag: str = raw_data.subject_tag
    folder_name: str = raw_data.folder_name
    is_pinned: Union[int, float] = raw_data.is_pinned
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "title": title,
        "content": content,
        "user_id": user_id,
        "is_pinned": is_pinned,
        "folder_name": folder_name,
        "subject_tag": subject_tag,
        "created_at_dt": created_at_dt,
        "updated_at_dt": updated_at_dt,
    }
    new_notes = models.Notes(**record_to_be_added)
    db.add(new_notes)
    db.commit()
    db.refresh(new_notes)
    notes_inserted_record = new_notes.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"notes_inserted_record": notes_inserted_record},
    }
    return res


async def put_notes_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutNotesId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    title: str = raw_data.title
    content: str = raw_data.content
    subject_tag: str = raw_data.subject_tag
    folder_name: str = raw_data.folder_name
    is_pinned: Union[int, float] = raw_data.is_pinned
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.Notes)
    query = query.filter(and_(models.Notes.id == id))
    notes_edited_record = query.first()

    if notes_edited_record:
        for key, value in {
            "id": id,
            "title": title,
            "content": content,
            "user_id": user_id,
            "is_pinned": is_pinned,
            "folder_name": folder_name,
            "subject_tag": subject_tag,
            "created_at_dt": created_at_dt,
            "updated_at_dt": updated_at_dt,
        }.items():
            setattr(notes_edited_record, key, value)

        db.commit()

        db.refresh(notes_edited_record)

        notes_edited_record = (
            notes_edited_record.to_dict()
            if hasattr(notes_edited_record, "to_dict")
            else vars(notes_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"notes_edited_record": notes_edited_record},
    }
    return res


async def delete_notes_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Notes)
    query = query.filter(and_(models.Notes.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        notes_deleted = record_to_delete.to_dict()
    else:
        notes_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"notes_deleted": notes_deleted},
    }
    return res


async def get_profiles_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Profiles)
    query = query.filter(and_(models.Profiles.id == id))

    profiles_one = query.first()

    profiles_one = (
        (
            profiles_one.to_dict()
            if hasattr(profiles_one, "to_dict")
            else vars(profiles_one)
        )
        if profiles_one
        else profiles_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"profiles_one": profiles_one},
    }
    return res


async def post_profiles(
    request: Request,
    db: Session,
    raw_data: schemas.PostProfiles,
):
    user_id: Union[int, float] = raw_data.user_id
    name: str = raw_data.name
    grade_level: str = raw_data.grade_level
    subjects_of_interest: str = raw_data.subjects_of_interest
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "name": name,
        "user_id": user_id,
        "grade_level": grade_level,
        "created_at_dt": created_at_dt,
        "subjects_of_interest": subjects_of_interest,
    }
    new_profiles = models.Profiles(**record_to_be_added)
    db.add(new_profiles)
    db.commit()
    db.refresh(new_profiles)
    profiles_inserted_record = new_profiles.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"profiles_inserted_record": profiles_inserted_record},
    }
    return res


async def put_profiles_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutProfilesId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    name: str = raw_data.name
    grade_level: str = raw_data.grade_level
    subjects_of_interest: str = raw_data.subjects_of_interest
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Profiles)
    query = query.filter(and_(models.Profiles.id == id))
    profiles_edited_record = query.first()

    if profiles_edited_record:
        for key, value in {
            "id": id,
            "name": name,
            "user_id": user_id,
            "grade_level": grade_level,
            "created_at_dt": created_at_dt,
            "subjects_of_interest": subjects_of_interest,
        }.items():
            setattr(profiles_edited_record, key, value)

        db.commit()

        db.refresh(profiles_edited_record)

        profiles_edited_record = (
            profiles_edited_record.to_dict()
            if hasattr(profiles_edited_record, "to_dict")
            else vars(profiles_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"profiles_edited_record": profiles_edited_record},
    }
    return res


async def delete_profiles_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Profiles)
    query = query.filter(and_(models.Profiles.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        profiles_deleted = record_to_delete.to_dict()
    else:
        profiles_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"profiles_deleted": profiles_deleted},
    }
    return res


async def get_practice_questions(
    request: Request,
    db: Session,
):

    query = db.query(models.PracticeQuestions)

    practice_questions_all = query.all()
    practice_questions_all = (
        [new_data.to_dict() for new_data in practice_questions_all]
        if practice_questions_all
        else practice_questions_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"practice_questions_all": practice_questions_all},
    }
    return res


async def get_practice_questions_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.PracticeQuestions)
    query = query.filter(and_(models.PracticeQuestions.id == id))

    practice_questions_one = query.first()

    practice_questions_one = (
        (
            practice_questions_one.to_dict()
            if hasattr(practice_questions_one, "to_dict")
            else vars(practice_questions_one)
        )
        if practice_questions_one
        else practice_questions_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"practice_questions_one": practice_questions_one},
    }
    return res


async def post_practice_questions(
    request: Request,
    db: Session,
    raw_data: schemas.PostPracticeQuestions,
):
    question_text: str = raw_data.question_text
    options: str = raw_data.options
    correct_answer: str = raw_data.correct_answer
    explanation: str = raw_data.explanation
    subject_tag: str = raw_data.subject_tag
    difficulty_level: str = raw_data.difficulty_level
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "options": options,
        "explanation": explanation,
        "subject_tag": subject_tag,
        "created_at_dt": created_at_dt,
        "question_text": question_text,
        "correct_answer": correct_answer,
        "difficulty_level": difficulty_level,
    }
    new_practice_questions = models.PracticeQuestions(**record_to_be_added)
    db.add(new_practice_questions)
    db.commit()
    db.refresh(new_practice_questions)
    practice_questions_inserted_record = new_practice_questions.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "practice_questions_inserted_record": practice_questions_inserted_record
        },
    }
    return res


async def put_practice_questions_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutPracticeQuestionsId,
):
    id: str = raw_data.id
    question_text: str = raw_data.question_text
    options: str = raw_data.options
    correct_answer: str = raw_data.correct_answer
    explanation: str = raw_data.explanation
    subject_tag: str = raw_data.subject_tag
    difficulty_level: str = raw_data.difficulty_level
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.PracticeQuestions)
    query = query.filter(and_(models.PracticeQuestions.id == id))
    practice_questions_edited_record = query.first()

    if practice_questions_edited_record:
        for key, value in {
            "id": id,
            "options": options,
            "explanation": explanation,
            "subject_tag": subject_tag,
            "created_at_dt": created_at_dt,
            "question_text": question_text,
            "correct_answer": correct_answer,
            "difficulty_level": difficulty_level,
        }.items():
            setattr(practice_questions_edited_record, key, value)

        db.commit()

        db.refresh(practice_questions_edited_record)

        practice_questions_edited_record = (
            practice_questions_edited_record.to_dict()
            if hasattr(practice_questions_edited_record, "to_dict")
            else vars(practice_questions_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"practice_questions_edited_record": practice_questions_edited_record},
    }
    return res


async def get_doubts_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Doubts)
    query = query.filter(and_(models.Doubts.id == id))

    doubts_one = query.first()

    doubts_one = (
        (doubts_one.to_dict() if hasattr(doubts_one, "to_dict") else vars(doubts_one))
        if doubts_one
        else doubts_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"doubts_one": doubts_one},
    }
    return res


async def delete_practice_questions_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.PracticeQuestions)
    query = query.filter(and_(models.PracticeQuestions.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        practice_questions_deleted = record_to_delete.to_dict()
    else:
        practice_questions_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"practice_questions_deleted": practice_questions_deleted},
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


async def post_doubts(
    request: Request,
    db: Session,
    raw_data: schemas.PostDoubts,
):
    user_id: Union[int, float] = raw_data.user_id
    question_text: str = raw_data.question_text
    question_image_url: str = raw_data.question_image_url
    answer_text: str = raw_data.answer_text
    subject_tag: str = raw_data.subject_tag
    is_resolved: Union[int, float] = raw_data.is_resolved
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "user_id": user_id,
        "answer_text": answer_text,
        "is_resolved": is_resolved,
        "subject_tag": subject_tag,
        "created_at_dt": created_at_dt,
        "question_text": question_text,
        "question_image_url": question_image_url,
    }
    new_doubts = models.Doubts(**record_to_be_added)
    db.add(new_doubts)
    db.commit()
    db.refresh(new_doubts)
    doubts_inserted_record = new_doubts.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"doubts_inserted_record": doubts_inserted_record},
    }
    return res


async def put_doubts_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutDoubtsId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    question_text: str = raw_data.question_text
    question_image_url: str = raw_data.question_image_url
    answer_text: str = raw_data.answer_text
    subject_tag: str = raw_data.subject_tag
    is_resolved: Union[int, float] = raw_data.is_resolved
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Doubts)
    query = query.filter(and_(models.Doubts.id == id))
    doubts_edited_record = query.first()

    if doubts_edited_record:
        for key, value in {
            "id": id,
            "user_id": user_id,
            "answer_text": answer_text,
            "is_resolved": is_resolved,
            "subject_tag": subject_tag,
            "created_at_dt": created_at_dt,
            "question_text": question_text,
            "question_image_url": question_image_url,
        }.items():
            setattr(doubts_edited_record, key, value)

        db.commit()

        db.refresh(doubts_edited_record)

        doubts_edited_record = (
            doubts_edited_record.to_dict()
            if hasattr(doubts_edited_record, "to_dict")
            else vars(doubts_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"doubts_edited_record": doubts_edited_record},
    }
    return res


async def delete_doubts_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Doubts)
    query = query.filter(and_(models.Doubts.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        doubts_deleted = record_to_delete.to_dict()
    else:
        doubts_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"doubts_deleted": doubts_deleted},
    }
    return res


async def put_question_attempts_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutQuestionAttemptsId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    question_id: Union[int, float] = raw_data.question_id
    selected_answer: str = raw_data.selected_answer
    is_correct: Union[int, float] = raw_data.is_correct
    attempted_at_dt: str = convert_to_datetime(raw_data.attempted_at_dt)

    query = db.query(models.QuestionAttempts)
    query = query.filter(and_(models.QuestionAttempts.id == id))
    question_attempts_edited_record = query.first()

    if question_attempts_edited_record:
        for key, value in {
            "id": id,
            "user_id": user_id,
            "is_correct": is_correct,
            "question_id": question_id,
            "attempted_at_dt": attempted_at_dt,
            "selected_answer": selected_answer,
        }.items():
            setattr(question_attempts_edited_record, key, value)

        db.commit()

        db.refresh(question_attempts_edited_record)

        question_attempts_edited_record = (
            question_attempts_edited_record.to_dict()
            if hasattr(question_attempts_edited_record, "to_dict")
            else vars(question_attempts_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"question_attempts_edited_record": question_attempts_edited_record},
    }
    return res


async def delete_question_attempts_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.QuestionAttempts)
    query = query.filter(and_(models.QuestionAttempts.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        question_attempts_deleted = record_to_delete.to_dict()
    else:
        question_attempts_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"question_attempts_deleted": question_attempts_deleted},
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
            """PI6_IzF_wWftKAYDyfsE3qVUweNZGaga8p7ntvXbiCA=""",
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
