from pydantic import BaseModel,Field,field_validator

import datetime

import uuid

from typing import Any, Dict, List,Optional,Tuple,Union

import re

class Doubts(BaseModel):
    user_id: int
    question_text: str
    question_image_url: Optional[str]=None
    answer_text: Optional[str]=None
    subject_tag: Optional[str]=None
    is_resolved: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None


class ReadDoubts(BaseModel):
    user_id: int
    question_text: str
    question_image_url: Optional[str]=None
    answer_text: Optional[str]=None
    subject_tag: Optional[str]=None
    is_resolved: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Notes(BaseModel):
    user_id: int
    title: str
    content: Optional[str]=None
    subject_tag: Optional[str]=None
    folder_name: Optional[str]=None
    is_pinned: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadNotes(BaseModel):
    user_id: int
    title: str
    content: Optional[str]=None
    subject_tag: Optional[str]=None
    folder_name: Optional[str]=None
    is_pinned: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class PracticeQuestions(BaseModel):
    question_text: str
    options: str
    correct_answer: str
    explanation: Optional[str]=None
    subject_tag: Optional[str]=None
    difficulty_level: Optional[str]=None
    created_at_dt: Optional[Any]=None


class ReadPracticeQuestions(BaseModel):
    question_text: str
    options: str
    correct_answer: str
    explanation: Optional[str]=None
    subject_tag: Optional[str]=None
    difficulty_level: Optional[str]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Profiles(BaseModel):
    user_id: int
    name: str
    grade_level: Optional[str]=None
    subjects_of_interest: Optional[str]=None
    created_at_dt: Optional[Any]=None


class ReadProfiles(BaseModel):
    user_id: int
    name: str
    grade_level: Optional[str]=None
    subjects_of_interest: Optional[str]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class QuestionAttempts(BaseModel):
    user_id: int
    question_id: int
    selected_answer: str
    is_correct: int
    attempted_at_dt: Optional[Any]=None


class ReadQuestionAttempts(BaseModel):
    user_id: int
    question_id: int
    selected_answer: str
    is_correct: int
    attempted_at_dt: Optional[Any]=None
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




class PostPlatformAuthPackageMaysonAuthUserRegister(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



class PostPlatformAuthPackageMaysonAuthUserLogin(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



class PostQuestionAttempts(BaseModel):
    user_id: int = Field(...)
    question_id: int = Field(...)
    selected_answer: str = Field(..., max_length=255)
    is_correct: int = Field(...)
    attempted_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostNotes(BaseModel):
    user_id: int = Field(...)
    title: str = Field(..., max_length=200)
    content: Optional[str]=None
    subject_tag: Optional[str]=None
    folder_name: Optional[str]=None
    is_pinned: Optional[int]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutNotesId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: int = Field(...)
    title: str = Field(..., max_length=200)
    content: Optional[str]=None
    subject_tag: Optional[str]=None
    folder_name: Optional[str]=None
    is_pinned: Optional[int]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostProfiles(BaseModel):
    user_id: int = Field(...)
    name: str = Field(..., max_length=100)
    grade_level: Optional[str]=None
    subjects_of_interest: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutProfilesId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: int = Field(...)
    name: str = Field(..., max_length=100)
    grade_level: Optional[str]=None
    subjects_of_interest: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostPracticeQuestions(BaseModel):
    question_text: str = Field(..., max_length=100)
    options: str = Field(..., max_length=100)
    correct_answer: str = Field(..., max_length=255)
    explanation: Optional[str]=None
    subject_tag: Optional[str]=None
    difficulty_level: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutPracticeQuestionsId(BaseModel):
    id: str = Field(..., max_length=100)
    question_text: str = Field(..., max_length=100)
    options: str = Field(..., max_length=100)
    correct_answer: str = Field(..., max_length=255)
    explanation: Optional[str]=None
    subject_tag: Optional[str]=None
    difficulty_level: Optional[str]=None
    created_at_dt: Optional[str]=None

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



class PostDoubts(BaseModel):
    user_id: Union[int, float] = Field(...)
    question_text: str = Field(..., max_length=100)
    question_image_url: Optional[str]=None
    answer_text: Optional[str]=None
    subject_tag: Optional[str]=None
    is_resolved: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutDoubtsId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    question_text: str = Field(..., max_length=100)
    question_image_url: Optional[str]=None
    answer_text: Optional[str]=None
    subject_tag: Optional[str]=None
    is_resolved: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutQuestionAttemptsId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    question_id: Union[int, float] = Field(...)
    selected_answer: str = Field(..., max_length=255)
    is_correct: Union[int, float] = Field(...)
    attempted_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



# Query Parameter Validation Schemas

class GetQuestionAttemptsIdQueryParams(BaseModel):
    """Query parameter validation for get_question_attempts_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetNotesIdQueryParams(BaseModel):
    """Query parameter validation for get_notes_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteNotesIdQueryParams(BaseModel):
    """Query parameter validation for delete_notes_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetProfilesIdQueryParams(BaseModel):
    """Query parameter validation for get_profiles_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteProfilesIdQueryParams(BaseModel):
    """Query parameter validation for delete_profiles_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetPracticeQuestionsIdQueryParams(BaseModel):
    """Query parameter validation for get_practice_questions_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetDoubtsIdQueryParams(BaseModel):
    """Query parameter validation for get_doubts_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeletePracticeQuestionsIdQueryParams(BaseModel):
    """Query parameter validation for delete_practice_questions_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetUsersIdQueryParams(BaseModel):
    """Query parameter validation for get_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteDoubtsIdQueryParams(BaseModel):
    """Query parameter validation for delete_doubts_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteQuestionAttemptsIdQueryParams(BaseModel):
    """Query parameter validation for delete_question_attempts_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteUsersIdQueryParams(BaseModel):
    """Query parameter validation for delete_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True
