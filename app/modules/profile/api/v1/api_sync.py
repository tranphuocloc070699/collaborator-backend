from app.modules.profile.domain.models import Profile
from fastapi import APIRouter, Depends, Request, status
from app.modules.profile.infrastructure.repository import ProfileRepository

from cores.component.sqlalchemy import get_db

router = APIRouter()


@router.post("/profile", status_code=status.HTTP_200_OK)
async def sync(
    req: Request,
    db=Depends(get_db),
):
    data = await req.json()
    result = None
    service = ProfileRepository(db)
    match data["event"]:
        case "create_profile":
            profile = Profile(
                id=data["id"],
                user_id=data["user_id"],
                full_name=data["full_name"],
                gender=data["gender"],
                # pro_dep_pos=data['user_dep_pos'],
            )
            if "user_dep_pos" in data:
                profile.pro_dep_pos = data["user_dep_pos"]
            result = await service.create(profile)
        case "delete_profile":
            result = await service.delete(profile, data["id"])
    return result
