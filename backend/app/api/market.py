from fastapi import APIRouter, Depends, HTTPException, Query
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from app.auth.jwt_handler import verify_token
from app.services.scheduler import get_cached_snapshot
from app.db.history_repo import HistoryRepo
from app.db.database import DEFAULT_DB_PATH

router = APIRouter()
security = HTTPBearer()
repo = HistoryRepo(DEFAULT_DB_PATH)


def _get_current_user(credentials: HTTPAuthorizationCredentials = Depends(security)):
    token_data = verify_token(credentials.credentials)
    if token_data is None:
        raise HTTPException(status_code=401, detail="Token 无效或已过期")
    return token_data


@router.get("/snapshot")
def get_snapshot(user=Depends(_get_current_user)):
    snapshot = get_cached_snapshot()
    if snapshot is None:
        raise HTTPException(status_code=503, detail="数据尚未就绪，请稍后再试")
    return snapshot


@router.get("/history")
def get_history(
    indicator: str = Query(..., description="指标名称，如 fear_greed, north_flow, margin, rsi_14"),
    days: int = Query(30, ge=1, le=365),
    user=Depends(_get_current_user),
):
    rows = repo.fetch(indicator, days=days)
    return {"indicator": indicator, "data": rows}
