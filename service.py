from sqlalchemy.orm import Session, aliased
from database import SessionLocal
from sqlalchemy import and_, or_
from typing import *
from fastapi import Request, UploadFile, HTTPException, status
import models, schemas
import boto3
import jwt
from datetime import datetime
import requests
import math
import random
import asyncio
from pathlib import Path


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


async def get_shivam_auth(request: Request, db: Session):

    query = db.query(models.ShivamAuth)

    shivam_auth_all = query.all()
    shivam_auth_all = (
        [new_data.to_dict() for new_data in shivam_auth_all]
        if shivam_auth_all
        else shivam_auth_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"shivam_auth_all": shivam_auth_all},
    }
    return res


async def get_shivam_auth_id(request: Request, db: Session, id: Union[int, float]):

    query = db.query(models.ShivamAuth)
    query = query.filter(and_(models.ShivamAuth.id == id))

    shivam_auth_one = query.first()

    shivam_auth_one = (
        (
            shivam_auth_one.to_dict()
            if hasattr(shivam_auth_one, "to_dict")
            else vars(shivam_auth_one)
        )
        if shivam_auth_one
        else shivam_auth_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"shivam_auth_one": shivam_auth_one},
    }
    return res


async def post_shivam_auth(
    request: Request,
    db: Session,
    raw_data: schemas.PostShivamAuth,
):
    email: str = raw_data.email
    password: str = raw_data.password
    mobile: str = raw_data.mobile

    record_to_be_added = {"email": email, "mobile": mobile, "password": password}
    new_shivam_auth = models.ShivamAuth(**record_to_be_added)
    db.add(new_shivam_auth)
    db.commit()
    db.refresh(new_shivam_auth)
    shivam_auth_inserted_record = new_shivam_auth.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"shivam_auth_inserted_record": shivam_auth_inserted_record},
    }
    return res


async def put_shivam_auth_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutShivamAuthId,
):
    id: Union[int, float] = raw_data.id
    email: str = raw_data.email
    password: str = raw_data.password
    mobile: str = raw_data.mobile

    query = db.query(models.ShivamAuth)
    query = query.filter(and_(models.ShivamAuth.id == id))
    shivam_auth_edited_record = query.first()

    if shivam_auth_edited_record:
        for key, value in {
            "id": id,
            "email": email,
            "mobile": mobile,
            "password": password,
        }.items():
            setattr(shivam_auth_edited_record, key, value)

        db.commit()

        db.refresh(shivam_auth_edited_record)

        shivam_auth_edited_record = (
            shivam_auth_edited_record.to_dict()
            if hasattr(shivam_auth_edited_record, "to_dict")
            else vars(shivam_auth_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"shivam_auth_edited_record": shivam_auth_edited_record},
    }
    return res


async def delete_shivam_auth_id(request: Request, db: Session, id: Union[int, float]):

    query = db.query(models.ShivamAuth)
    query = query.filter(and_(models.ShivamAuth.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        shivam_auth_deleted = record_to_delete.to_dict()
    else:
        shivam_auth_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"shivam_auth_deleted": shivam_auth_deleted},
    }
    return res


async def post_platform_auth_package_mayson_auth_user_login(
    request: Request,
    db: Session,
    raw_data: schemas.PostPlatformAuthPackageMaysonAuthUserLogin,
):
    email: str = raw_data.email
    password: str = raw_data.password

    query = db.query(models.ShivamAuth)
    query = query.filter(and_(models.ShivamAuth.email == email))

    oneRecord = query.first()

    oneRecord = (
        (oneRecord.to_dict() if hasattr(oneRecord, "to_dict") else vars(oneRecord))
        if oneRecord
        else oneRecord
    )

    if oneRecord:
        from passlib.hash import md5_crypt

        password_hash = oneRecord["password"]
        password_valid = md5_crypt.verify(password, password_hash)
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

    query = db.query(models.ShivamAuth)
    query = query.filter(and_(models.ShivamAuth.email == email))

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

    secret_key = """hjgjdhgdhgkjdgkjdhjhghkdjhgkjdfhg"""
    bs_jwt_payload = {
        "exp": int(datetime.now(timezone.utc).timestamp() + 10080),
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


async def post_platform_auth_package_mayson_auth_user_register(
    request: Request,
    db: Session,
    raw_data: schemas.PostPlatformAuthPackageMaysonAuthUserRegister,
):
    mobile: str = raw_data.mobile
    email: str = raw_data.email
    password: str = raw_data.password

    query = db.query(models.ShivamAuth)
    query = query.filter(and_(models.ShivamAuth.email == email))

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

    record_to_be_added = {"email": email, "mobile": mobile, "password": encrypt_pass}
    new_shivam_auth = models.ShivamAuth(**record_to_be_added)
    db.add(new_shivam_auth)
    db.commit()
    db.refresh(new_shivam_auth)
    post_user_record = new_shivam_auth.to_dict()

    res = {"status": 200, "message": "User registered successfully", "data": {}}
    return res
