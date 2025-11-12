from fastapi import APIRouter, Depends, HTTPException, Response
from sqlalchemy.orm import Session
from app import schemas, models
from app.database import get_db

import httpx


router = APIRouter()

@router.post("/cats")
async def create_cat(cat: schemas.CatCreate,db: Session = Depends(get_db)):
    async with httpx.AsyncClient() as client:
        try:
            response = await client.get("https://api.thecatapi.com/v1/breeds")
            response.raise_for_status()
            breeds_data = response.json()
            valid_breeds = [breed['name'] for breed in breeds_data]

            if cat.breed not in valid_breeds:
                raise HTTPException(
                    status_code=400,
                    detail=f"Breed '{cat.breed}' is not recognized by TheCatAPI. Please check the spelling."
                )

        except httpx.HTTPError:
            raise HTTPException(
                status_code=503,
                detail="Validation service (TheCatAPI) is currently unavailable."
            )

    db_cat = models.Cat(
        name=cat.name,
        years_of_experience=cat.years_of_experience,
        salary=cat.salary,
        breed=cat.breed
    )
    db.add(db_cat)
    db.commit()
    db.refresh(db_cat)
    return db_cat


@router.get("/cats")
async def get_all_cats(db: Session = Depends(get_db)):
    cat_list = db.query(models.Cat).all()
    return cat_list


@router.get("/cats/{cat_id}")
async def get_one_cat(cat_id: int, db: Session = Depends(get_db)):
    one_cat = db.query(models.Cat).filter(models.Cat.id == cat_id).first()
    if not one_cat:
        raise HTTPException(status_code=404, detail=f"Cat with id {cat_id} not found")
    return one_cat


@router.put("/cats/{cat_id}")
async def update_cat_salary(cat_id: int,new_data: schemas.CatUpdateSalary,db: Session = Depends(get_db)):
    cat = db.query(models.Cat).filter(models.Cat.id == cat_id).first()
    if not cat:
        raise HTTPException(status_code=404, detail=f"Cat with id {cat_id} not found")

    cat.salary = new_data.salary

    db.commit()
    db.refresh(cat)
    return cat



@router.delete("/cats/{cat_id}")
async def delete_cat(cat_id: int, db: Session = Depends(get_db)):
    cat = db.query(models.Cat).filter(models.Cat.id == cat_id).first()
    if not cat:
        raise HTTPException(status_code=404, detail=f"Cat with id {cat_id} not found")
    db.delete(cat)
    db.commit()
    return Response(status_code=204)



@router.post("/missions")
async def create_mission(mission: schemas.MissionCreate,db: Session = Depends(get_db)):
    db_mission = models.Mission()

    db_targets = []
    for target_in in mission.targets:
        new_target = models.Target(
            name=target_in.name,
            country=target_in.country
        )
        db_targets.append(new_target)
    db_mission.targets = db_targets

    db.add(db_mission)
    db.commit()
    db.refresh(db_mission)
    return db_mission


@router.get("/missions")
async def get_all_missions(db: Session = Depends(get_db)):
    mission_list = db.query(models.Mission).all()
    return mission_list


@router.get("/missions/{mission_id}")
async def get_one_mission(mission_id: int, db: Session = Depends(get_db)):
    one_mission = db.query(models.Mission).filter(models.Mission.id == mission_id).first()
    if not one_mission:
        raise HTTPException(status_code=404, detail=f"Mission with id {mission_id} not found")
    return one_mission



@router.delete("/missions/{mission_id}")
async def delete_one_mission(mission_id: int, db: Session = Depends(get_db)):
    mission = db.query(models.Mission).filter(models.Mission.id == mission_id).first()
    if not mission:
        raise HTTPException(status_code=404, detail=f"Mission with id {mission_id} not found")
    if mission.cat:
        raise HTTPException(status_code=400,detail="Mission cannot be deleted because it is currently assigned to a cat.")

    db.delete(mission)
    db.commit()
    return Response(status_code=204)


@router.put("/missions/{mission_id}/assign_cat/{cat_id}")
async def assign_cat_to_mission(cat_id: int, mission_id: int, db: Session = Depends(get_db)):
    cat = db.query(models.Cat).filter(models.Cat.id == cat_id).first()
    if not cat:
        raise HTTPException(status_code=404, detail=f"Cat with id {cat_id} not found")

    mission = db.query(models.Mission).filter(models.Mission.id == mission_id).first()
    if not mission:
        raise HTTPException(status_code=404, detail=f"Mission with id {mission_id} not found")

    if cat.mission:
        raise HTTPException(status_code=400, detail="Cat is already on a mission")

    cat.mission = mission
    db.commit()

    return {"status": "Mission assigned", "cat_name": cat.name, "mission_id": mission.id}




@router.put("/targets/{target_id}/notes", status_code=200)
async def update_target_notes(target_id: int, new_data: schemas.TargetUpdateNotes, db: Session = Depends(get_db)):
    target = db.query(models.Target).filter(models.Target.id == target_id).first()
    if not target:
        raise HTTPException(status_code=404, detail=f"Target with id {target_id} not found")

    # assuming that mission always is
    if target.complete or target.mission.complete:
        raise HTTPException(status_code=400, detail="Notes cannot be updated: The target or the mission is already completed.")

    target.notes = new_data.notes
    db.commit()
    db.refresh(target)

    return target


@router.patch("/targets/{target_id}/complete")
async def mark_target_as_completed(target_id: int, db: Session = Depends(get_db)):
    target = db.query(models.Target).filter(models.Target.id == target_id).first()

    if not target:
        raise HTTPException(status_code=404, detail=f"Target with id {target_id} not found")

    if target.complete:
        raise HTTPException(status_code=400, detail="Target is already marked as completed.")

    if target.mission.complete:
        raise HTTPException(status_code=400, detail="Cannot complete target: Mission is already completed.")

    target.complete = True
    db.add(target)

    mission = target.mission

    incomplete_targets_count = db.query(models.Target).filter(
        models.Target.mission_id == mission.id,
        models.Target.complete == False
    ).count()

    if incomplete_targets_count == 0:
        mission.complete = True

    db.commit()
    db.refresh(target)
    return target

