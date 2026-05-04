import uuid
from typing import Literal

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.deps import get_current_user
from app.core.plans import check_plan_limit
from app.schemas.analysis import AnalysisReportRead
from app.schemas.user import UserRead
from app.services import agent as agent_service
from app.services import analysis as analysis_service
from app.services import match as match_service
from app.services import player as player_service
from app.services import team as team_service

router = APIRouter(prefix="/analysis", tags=["analysis"])

POSTGAME_AGENT = "postgame-analyst"
PLAYER_AGENT = "player-analyst"
TEAM_AGENT = "team-analyst"


@router.post("/match/{match_id}", response_model=AnalysisReportRead, status_code=201)
async def analyse_match(
    match_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    current_user: UserRead = Depends(get_current_user),
) -> AnalysisReportRead:
    match = await match_service.get_match(db, match_id)
    if match is None:
        raise HTTPException(status_code=404, detail="Match not found")

    await check_plan_limit(db, current_user)

    user_message = (
        f"Analiza el partido con match_id={match_id}. "
        "Proporciona el resumen completo, los jugadores destacados, "
        "los puntos clave del juego y las observaciones de rendimiento de cada equipo."
    )

    try:
        analysis_text = await agent_service.run_agent(
            agent_name=POSTGAME_AGENT,
            user_message=user_message,
            db=db,
        )
    except (ValueError, FileNotFoundError) as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Agent error: {exc}") from exc

    return await analysis_service.create_report(
        db=db,
        agent_name=POSTGAME_AGENT,
        analysis_text=analysis_text,
        subject_type="match",
        match_id=match_id,
        created_by_user_id=current_user.id,
    )


@router.get("/match/{match_id}", response_model=list[AnalysisReportRead])
async def list_match_reports(
    match_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
) -> list[AnalysisReportRead]:
    match = await match_service.get_match(db, match_id)
    if match is None:
        raise HTTPException(status_code=404, detail="Match not found")
    return await analysis_service.list_reports_for_match(db, match_id)


@router.post("/player/{player_id}", response_model=AnalysisReportRead, status_code=201)
async def analyse_player(
    player_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    current_user: UserRead = Depends(get_current_user),
) -> AnalysisReportRead:
    player = await player_service.get_player(db, player_id)
    if player is None:
        raise HTTPException(status_code=404, detail="Player not found")

    await check_plan_limit(db, current_user)

    user_message = (
        f"Analiza el rendimiento del jugador con player_id={player_id}. "
        "Proporciona resumen del jugador, rendimiento reciente partido a partido, "
        "fortalezas observadas y puntos de mejora."
    )

    try:
        analysis_text = await agent_service.run_agent(
            agent_name=PLAYER_AGENT,
            user_message=user_message,
            db=db,
        )
    except (ValueError, FileNotFoundError) as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Agent error: {exc}") from exc

    return await analysis_service.create_report(
        db=db,
        agent_name=PLAYER_AGENT,
        analysis_text=analysis_text,
        subject_type="player",
        player_id=player_id,
        created_by_user_id=current_user.id,
    )


@router.get("/player/{player_id}", response_model=list[AnalysisReportRead])
async def list_player_reports(
    player_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
) -> list[AnalysisReportRead]:
    player = await player_service.get_player(db, player_id)
    if player is None:
        raise HTTPException(status_code=404, detail="Player not found")
    return await analysis_service.list_reports_for_player(db, player_id)


@router.post("/team/{team_id}", response_model=AnalysisReportRead, status_code=201)
async def analyse_team(
    team_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    current_user: UserRead = Depends(get_current_user),
) -> AnalysisReportRead:
    team = await team_service.get_team(db, team_id)
    if team is None:
        raise HTTPException(status_code=404, detail="Team not found")

    await check_plan_limit(db, current_user)

    user_message = (
        f"Analiza el rendimiento del equipo con team_id={team_id}. "
        "Proporciona resumen del equipo, rendimiento reciente partido a partido, "
        "fortalezas observadas, debilidades o áreas de mejora y observaciones generales."
    )

    try:
        analysis_text = await agent_service.run_agent(
            agent_name=TEAM_AGENT,
            user_message=user_message,
            db=db,
        )
    except (ValueError, FileNotFoundError) as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Agent error: {exc}") from exc

    return await analysis_service.create_report(
        db=db,
        agent_name=TEAM_AGENT,
        analysis_text=analysis_text,
        subject_type="team",
        team_id=team_id,
        created_by_user_id=current_user.id,
    )


@router.get("/team/{team_id}", response_model=list[AnalysisReportRead])
async def list_team_reports(
    team_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
) -> list[AnalysisReportRead]:
    team = await team_service.get_team(db, team_id)
    if team is None:
        raise HTTPException(status_code=404, detail="Team not found")
    return await analysis_service.list_reports_for_team(db, team_id)


@router.get("/my-reports", response_model=list[AnalysisReportRead])
async def my_reports(
    limit: int = Query(20, ge=1, le=100),
    subject_type: Literal["match", "player", "team"] | None = Query(None),
    db: AsyncSession = Depends(get_db),
    current_user: UserRead = Depends(get_current_user),
) -> list[AnalysisReportRead]:
    return await analysis_service.list_reports_for_user(
        db,
        user_id=current_user.id,
        limit=limit,
        subject_type=subject_type,
    )


@router.get("/reports/{report_id}", response_model=AnalysisReportRead)
async def get_report(
    report_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
) -> AnalysisReportRead:
    report = await analysis_service.get_report(db, report_id)
    if report is None:
        raise HTTPException(status_code=404, detail="Report not found")
    return report
