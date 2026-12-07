from fastapi import FastAPI, APIRouter, HTTPException, Depends, Request, Response, Body
from fastapi.security import HTTPBearer
from dotenv import load_dotenv
from starlette.middleware.cors import CORSMiddleware
from motor.motor_asyncio import AsyncIOMotorClient
import os
import re
import logging
from pathlib import Path
from pydantic import BaseModel, Field, EmailStr
from typing import List, Optional
import uuid
import asyncio
from datetime import datetime, timezone, timedelta
import jwt
import bcrypt
import httpx
import pandas as pd

ROOT_DIR = Path(__file__).parent
load_dotenv(ROOT_DIR / '.env')

# MongoDB connection
mongo_url = os.environ['MONGO_URL']
client = AsyncIOMotorClient(mongo_url)
db = client[os.environ['DB_NAME']]

# JWT Configuration
JWT_SECRET = os.environ.get('JWT_SECRET', 'consensus_ai_jwt_secret_key_2024_secure')
JWT_ALGORITHM = "HS256"
JWT_EXPIRATION_DAYS = 7

# LLM Key
EMERGENT_LLM_KEY = os.environ.get('EMERGENT_LLM_KEY')

# Create the main app
app = FastAPI(title="Consensus AI API")

# Create routers
api_router = APIRouter(prefix="/api")
auth_router = APIRouter(prefix="/auth", tags=["Authentication"])
consensus_router = APIRouter(prefix="/consensus", tags=["Consensus"])
assets_router = APIRouter(prefix="/assets", tags=["Regulated Assets"])
sectors_router = APIRouter(prefix="/sectors", tags=["Sector Analysis"])
settings_router = APIRouter(prefix="/settings", tags=["Settings"])
commodities_router = APIRouter(prefix="/commodities", tags=["Commodities"])

security = HTTPBearer(auto_error=False)

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# ============ MODELS ============

class UserCreate(BaseModel):
    email: EmailStr
    password: str
    name: str

class UserLogin(BaseModel):
    email: EmailStr
    password: str

class AdminLogin(BaseModel):
    username: str
    password: str

class UserResponse(BaseModel):
    user_id: str
    email: str
    name: str
    picture: Optional[str] = None
    created_at: datetime

class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserResponse

class ConsensusRequest(BaseModel):
    ticker: str
    asset_type: str  # action, etf, crypto, obligation
    timeframe: str   # court_terme, moyen_terme, long_terme
    model: str       # gpt-5.2, gemini-3-flash, claude-sonnet-4.5

class TechnicalIndicators(BaseModel):
    sma_20: Optional[float] = None
    sma_50: Optional[float] = None
    sma_200: Optional[float] = None
    ema_12: Optional[float] = None
    ema_26: Optional[float] = None
    rsi_14: Optional[float] = None
    macd: Optional[float] = None
    macd_signal: Optional[float] = None
    macd_histogram: Optional[float] = None
    bollinger_upper: Optional[float] = None
    bollinger_middle: Optional[float] = None
    bollinger_lower: Optional[float] = None
    current_price: Optional[float] = None
    volume_avg_20: Optional[float] = None
    volume_current: Optional[float] = None
    support: Optional[float] = None
    resistance: Optional[float] = None
    atr_14: Optional[float] = None

class ConsensusResult(BaseModel):
    id: str
    ticker: str
    asset_type: str
    timeframe: str
    model: str
    consensus: str
    recommendation: str
    confidence: str
    score_market: Optional[int] = None
    score_technical: Optional[int] = None
    key_points: List[str]
    sources: List[str]
    technical: Optional[TechnicalIndicators] = None
    created_at: datetime

class SearchHistoryItem(BaseModel):
    id: str
    ticker: str
    asset_type: str
    timeframe: str
    model: str
    recommendation: str
    confidence: str
    score_market: Optional[int] = None
    score_technical: Optional[int] = None
    created_at: datetime

class WatchlistItem(BaseModel):
    id: str
    ticker: str
    asset_type: str
    timeframe: str
    last_recommendation: Optional[str] = None
    last_confidence: Optional[str] = None
    last_updated: Optional[datetime] = None
    created_at: datetime

class WatchlistCreate(BaseModel):
    ticker: str
    asset_type: str
    timeframe: str

class SuggestionsRequest(BaseModel):
    asset_type: str  # action, etf
    regulation: str  # tout, us, eu
    horizon: str     # 1_mois, 3_mois, 6_mois, 1_an, 5_ans, 10_ans
    model: str       # gpt-5.2, gemini-3-flash, claude-sonnet-4.5
    min_score_market: Optional[int] = 1
    min_score_technical: Optional[int] = 1

class SuggestedTicker(BaseModel):
    ticker: str
    name: str
    recommendation: str
    confidence: str
    score_market: Optional[int] = None
    score_technical: Optional[int] = None
    reason: str
    technical: Optional[TechnicalIndicators] = None

class SuggestionsResponse(BaseModel):
    id: str
    asset_type: str
    regulation: str
    horizon: str
    model: str
    suggestions: List[SuggestedTicker]
    created_at: datetime

class CompareRequest(BaseModel):
    ticker: str
    asset_type: str
    timeframe: str

class CompareModelResult(BaseModel):
    model: str
    consensus: str
    recommendation: str
    confidence: str
    score_market: Optional[int] = None
    key_points: List[str]
    sources: List[str]
    error: Optional[str] = None

class CompareResponse(BaseModel):
    id: str
    ticker: str
    asset_type: str
    timeframe: str
    results: List[CompareModelResult]
    technical: Optional[TechnicalIndicators] = None
    score_technical: Optional[int] = None
    created_at: datetime

# ============ REGULATED ASSETS MODELS ============

class RegulatedAsset(BaseModel):
    id: Optional[str] = None
    ticker: str
    name: str
    type: str  # action, etf, obligation
    market: str  # euronext_paris, xetra, euronext_amsterdam, lse, etc.
    country: str  # FR, DE, NL, BE, IT, ES, etc.
    sector: Optional[str] = None
    isin: Optional[str] = None
    currency: str = "EUR"
    index_membership: Optional[List[str]] = None  # CAC40, SBF120, DAX, etc.
    is_active: bool = True
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None

class RegulatedAssetCreate(BaseModel):
    ticker: str
    name: str
    type: str
    market: str
    country: str
    sector: Optional[str] = None
    isin: Optional[str] = None
    currency: str = "EUR"
    index_membership: Optional[List[str]] = None

class RegulatedAssetUpdate(BaseModel):
    name: Optional[str] = None
    type: Optional[str] = None
    market: Optional[str] = None
    country: Optional[str] = None
    sector: Optional[str] = None
    isin: Optional[str] = None
    currency: Optional[str] = None
    index_membership: Optional[List[str]] = None
    is_active: Optional[bool] = None

class AssetWithPrice(BaseModel):
    id: str
    ticker: str
    name: str
    type: str
    market: str
    country: str
    sector: Optional[str] = None
    isin: Optional[str] = None
    currency: str
    index_membership: Optional[List[str]] = None
    current_price: Optional[float] = None
    change_percent: Optional[float] = None
    market_cap: Optional[str] = None

class AssetsListResponse(BaseModel):
    assets: List[AssetWithPrice]
    total: int
    page: int
    per_page: int
    filters: dict

# ============ HELPER FUNCTIONS ============

def hash_password(password: str) -> str:
    return bcrypt.hashpw(password.encode(), bcrypt.gensalt()).decode()

def verify_password(password: str, hashed: str) -> bool:
    return bcrypt.checkpw(password.encode(), hashed.encode())

def create_jwt_token(user_id: str) -> str:
    payload = {
        "user_id": user_id,
        "exp": datetime.now(timezone.utc) + timedelta(days=JWT_EXPIRATION_DAYS),
        "iat": datetime.now(timezone.utc)
    }
    return jwt.encode(payload, JWT_SECRET, algorithm=JWT_ALGORITHM)

def decode_jwt_token(token: str) -> dict:
    try:
        return jwt.decode(token, JWT_SECRET, algorithms=[JWT_ALGORITHM])
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Token expired")
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=401, detail="Invalid token")

async def get_current_user(request: Request) -> dict:
    # Check cookie first
    token = request.cookies.get("session_token")
    
    # Then check Authorization header
    if not token:
        auth_header = request.headers.get("Authorization")
        if auth_header and auth_header.startswith("Bearer "):
            token = auth_header.split(" ")[1]
    
    if not token:
        raise HTTPException(status_code=401, detail="Not authenticated")
    
    # Check if it's a Google OAuth session token
    session_doc = await db.user_sessions.find_one({"session_token": token}, {"_id": 0})
    if session_doc:
        expires_at = session_doc["expires_at"]
        if isinstance(expires_at, str):
            expires_at = datetime.fromisoformat(expires_at)
        if expires_at.tzinfo is None:
            expires_at = expires_at.replace(tzinfo=timezone.utc)
        if expires_at < datetime.now(timezone.utc):
            raise HTTPException(status_code=401, detail="Session expired")
        
        user_doc = await db.users.find_one({"user_id": session_doc["user_id"]}, {"_id": 0})
        if not user_doc:
            raise HTTPException(status_code=401, detail="User not found")
        return user_doc
    
    # Otherwise, decode JWT token
    payload = decode_jwt_token(token)
    user_doc = await db.users.find_one({"user_id": payload["user_id"]}, {"_id": 0})
    if not user_doc:
        raise HTTPException(status_code=401, detail="User not found")
    return user_doc

# ============ AUTH ROUTES ============

@auth_router.post("/register", response_model=TokenResponse)
async def register(user_data: UserCreate):
    # Check if user exists
    existing = await db.users.find_one({"email": user_data.email}, {"_id": 0})
    if existing:
        raise HTTPException(status_code=400, detail="Email already registered")
    
    user_id = f"user_{uuid.uuid4().hex[:12]}"
    user_doc = {
        "user_id": user_id,
        "email": user_data.email,
        "name": user_data.name,
        "password_hash": hash_password(user_data.password),
        "picture": None,
        "created_at": datetime.now(timezone.utc).isoformat()
    }
    
    await db.users.insert_one(user_doc)
    
    token = create_jwt_token(user_id)
    
    user_response = UserResponse(
        user_id=user_id,
        email=user_data.email,
        name=user_data.name,
        picture=None,
        created_at=datetime.now(timezone.utc)
    )
    
    return TokenResponse(access_token=token, user=user_response)

@auth_router.post("/login", response_model=TokenResponse)
async def login(credentials: UserLogin):
    user_doc = await db.users.find_one({"email": credentials.email}, {"_id": 0})
    if not user_doc:
        raise HTTPException(status_code=401, detail="Invalid credentials")
    
    if "password_hash" not in user_doc or not verify_password(credentials.password, user_doc["password_hash"]):
        raise HTTPException(status_code=401, detail="Invalid credentials")
    
    token = create_jwt_token(user_doc["user_id"])
    
    created_at = user_doc["created_at"]
    if isinstance(created_at, str):
        created_at = datetime.fromisoformat(created_at)
    
    user_response = UserResponse(
        user_id=user_doc["user_id"],
        email=user_doc["email"],
        name=user_doc["name"],
        picture=user_doc.get("picture"),
        created_at=created_at
    )
    
    return TokenResponse(access_token=token, user=user_response)

@auth_router.post("/session")
async def exchange_session(request: Request, response: Response):
    """Exchange Google OAuth session_id for session data"""
    body = await request.json()
    session_id = body.get("session_id")
    
    if not session_id:
        raise HTTPException(status_code=400, detail="session_id required")
    
    # Call Emergent Auth to get session data
    async with httpx.AsyncClient() as http_client:
        try:
            auth_response = await http_client.get(
                "https://demobackend.emergentagent.com/auth/v1/env/oauth/session-data",
                headers={"X-Session-ID": session_id}
            )
            if auth_response.status_code != 200:
                raise HTTPException(status_code=401, detail="Invalid session")
            
            session_data = auth_response.json()
        except Exception as e:
            logger.error(f"Auth service error: {e}")
            raise HTTPException(status_code=500, detail="Authentication service error")
    
    # Check if user exists
    user_doc = await db.users.find_one({"email": session_data["email"]}, {"_id": 0})
    
    if user_doc:
        user_id = user_doc["user_id"]
        # Update user info if needed
        await db.users.update_one(
            {"user_id": user_id},
            {"$set": {
                "name": session_data["name"],
                "picture": session_data.get("picture")
            }}
        )
    else:
        # Create new user
        user_id = f"user_{uuid.uuid4().hex[:12]}"
        user_doc = {
            "user_id": user_id,
            "email": session_data["email"],
            "name": session_data["name"],
            "picture": session_data.get("picture"),
            "created_at": datetime.now(timezone.utc).isoformat()
        }
        await db.users.insert_one(user_doc)
    
    # Store session
    session_token = session_data.get("session_token", f"session_{uuid.uuid4().hex}")
    expires_at = datetime.now(timezone.utc) + timedelta(days=7)
    
    await db.user_sessions.update_one(
        {"user_id": user_id},
        {"$set": {
            "user_id": user_id,
            "session_token": session_token,
            "expires_at": expires_at.isoformat(),
            "created_at": datetime.now(timezone.utc).isoformat()
        }},
        upsert=True
    )
    
    # Set cookie
    response.set_cookie(
        key="session_token",
        value=session_token,
        httponly=True,
        secure=True,
        samesite="none",
        path="/",
        max_age=7 * 24 * 60 * 60
    )
    
    # Get updated user doc
    user_doc = await db.users.find_one({"user_id": user_id}, {"_id": 0})
    created_at = user_doc["created_at"]
    if isinstance(created_at, str):
        created_at = datetime.fromisoformat(created_at)
    
    return {
        "user_id": user_id,
        "email": user_doc["email"],
        "name": user_doc["name"],
        "picture": user_doc.get("picture"),
        "created_at": created_at.isoformat()
    }

@auth_router.get("/me", response_model=UserResponse)
async def get_me(user: dict = Depends(get_current_user)):
    created_at = user["created_at"]
    if isinstance(created_at, str):
        created_at = datetime.fromisoformat(created_at)
    
    return UserResponse(
        user_id=user["user_id"],
        email=user["email"],
        name=user["name"],
        picture=user.get("picture"),
        created_at=created_at
    )

@auth_router.post("/logout")
async def logout(request: Request, response: Response):
    token = request.cookies.get("session_token")
    if token:
        await db.user_sessions.delete_one({"session_token": token})
    
    response.delete_cookie(key="session_token", path="/")
    return {"message": "Logged out successfully"}

# ============ ADMIN ROUTES ============

ADMIN_USERNAME = "consensus"
ADMIN_PASSWORD = "728592"

@auth_router.post("/admin/login")
async def admin_login(credentials: AdminLogin):
    """Admin login with hardcoded credentials"""
    if credentials.username != ADMIN_USERNAME or credentials.password != ADMIN_PASSWORD:
        raise HTTPException(status_code=401, detail="Invalid admin credentials")
    
    # Create admin token
    admin_token = f"admin_{uuid.uuid4().hex}"
    expires_at = datetime.now(timezone.utc) + timedelta(hours=24)
    
    await db.admin_sessions.update_one(
        {"username": ADMIN_USERNAME},
        {"$set": {
            "username": ADMIN_USERNAME,
            "token": admin_token,
            "expires_at": expires_at.isoformat(),
            "created_at": datetime.now(timezone.utc).isoformat()
        }},
        upsert=True
    )
    
    return {"token": admin_token, "username": ADMIN_USERNAME}

async def get_admin(request: Request) -> dict:
    """Verify admin token"""
    auth_header = request.headers.get("Authorization")
    if not auth_header or not auth_header.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="Admin token required")
    
    token = auth_header.split(" ")[1]
    
    session = await db.admin_sessions.find_one({"token": token}, {"_id": 0})
    if not session:
        raise HTTPException(status_code=401, detail="Invalid admin token")
    
    expires_at = datetime.fromisoformat(session["expires_at"])
    if expires_at.tzinfo is None:
        expires_at = expires_at.replace(tzinfo=timezone.utc)
    
    if expires_at < datetime.now(timezone.utc):
        raise HTTPException(status_code=401, detail="Admin session expired")
    
    return {"username": session["username"]}

@auth_router.get("/admin/stats")
async def get_admin_stats(admin: dict = Depends(get_admin)):
    """Get platform statistics for admin"""
    total_users = await db.users.count_documents({})
    total_searches = await db.consensus_searches.count_documents({})
    total_suggestions = await db.suggestions.count_documents({})
    total_watchlist = await db.watchlist.count_documents({})
    
    # Recent users
    recent_users = await db.users.find(
        {},
        {"_id": 0, "password_hash": 0}
    ).sort("created_at", -1).limit(10).to_list(10)
    
    # Recent searches
    recent_searches = await db.consensus_searches.find(
        {},
        {"_id": 0, "consensus": 0, "key_points": 0, "sources": 0}
    ).sort("created_at", -1).limit(20).to_list(20)
    
    return {
        "stats": {
            "total_users": total_users,
            "total_searches": total_searches,
            "total_suggestions": total_suggestions,
            "total_watchlist_items": total_watchlist
        },
        "recent_users": recent_users,
        "recent_searches": recent_searches
    }

@auth_router.get("/admin/users")
async def get_all_users(admin: dict = Depends(get_admin)):
    """Get all users for admin"""
    users = await db.users.find(
        {},
        {"_id": 0, "password_hash": 0}
    ).sort("created_at", -1).to_list(1000)
    
    return {"users": users}

@auth_router.delete("/admin/users/{user_id}")
async def delete_user(user_id: str, admin: dict = Depends(get_admin)):
    """Delete a user (admin only)"""
    result = await db.users.delete_one({"user_id": user_id})
    if result.deleted_count == 0:
        raise HTTPException(status_code=404, detail="User not found")
    
    # Also delete user's data
    await db.user_sessions.delete_many({"user_id": user_id})
    await db.consensus_searches.delete_many({"user_id": user_id})
    await db.watchlist.delete_many({"user_id": user_id})
    
    return {"message": "User and all associated data deleted"}

# ============ STOCK CHART DATA ============

@api_router.get("/stocks/{symbol}/chart")
async def get_stock_chart(symbol: str, period: str = "1mo"):
    """Get historical stock data for charting"""
    import yfinance as yf
    
    valid_periods = ["1d", "5d", "1mo", "3mo", "6mo", "1y", "2y", "5y"]
    if period not in valid_periods:
        period = "1mo"
    
    # Intraday periods need a finer interval, otherwise "1d" returns a single point
    interval = {"1d": "5m", "5d": "30m"}.get(period, "1d")
    intraday = interval != "1d"

    try:
        ticker = yf.Ticker(symbol)
        hist = ticker.history(period=period, interval=interval)
        if hist.empty and intraday:
            # Market closed / no intraday data: fall back to daily candles
            hist = ticker.history(period="5d" if period == "1d" else "1mo")
            intraday = False

        if hist.empty:
            raise HTTPException(status_code=404, detail=f"Aucune donnée trouvée pour {symbol}")

        # Get current info (yfinance may fail or return partial data)
        try:
            info = ticker.info or {}
        except Exception:
            info = {}

        def _round(value):
            if value is None or pd.isna(value):
                return None
            # Keep more precision for low-priced assets (e.g. some cryptos)
            return round(float(value), 4 if abs(value) < 1 else 2)

        # Format data for chart
        chart_data = []
        for date, row in hist.iterrows():
            if pd.isna(row["Close"]):
                continue
            chart_data.append({
                "date": date.isoformat() if intraday else date.strftime("%Y-%m-%d"),
                "open": _round(row["Open"]),
                "high": _round(row["High"]),
                "low": _round(row["Low"]),
                "close": _round(row["Close"]),
                "volume": int(row["Volume"]) if not pd.isna(row["Volume"]) else 0
            })

        if not chart_data:
            raise HTTPException(status_code=404, detail=f"Aucune donnée trouvée pour {symbol}")
        
        # Calculate change
        if len(chart_data) >= 2:
            first_close = chart_data[0]["close"]
            last_close = chart_data[-1]["close"]
            change = last_close - first_close
            change_percent = (change / first_close) * 100 if first_close > 0 else 0
        else:
            change = 0
            change_percent = 0
        
        current_price = info.get("currentPrice") or info.get("regularMarketPrice") or chart_data[-1]["close"]

        return {
            "symbol": symbol.upper(),
            "name": info.get("shortName") or info.get("longName") or symbol,
            "currency": info.get("currency") or "USD",
            "current_price": _round(current_price),
            "change": _round(change),
            "change_percent": round(change_percent, 2),
            "period": period,
            "data": chart_data
        }

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Stock chart error for {symbol}: {e}")
        raise HTTPException(status_code=500, detail=f"Error fetching data for {symbol}")

# ============ TECHNICAL ANALYSIS ============

def calculate_technical_indicators(ticker: str) -> tuple:
    """Calculate real technical indicators from yfinance data. Returns (TechnicalIndicators, context_string)"""
    import yfinance as yf
    import numpy as np

    try:
        t = yf.Ticker(ticker)
        hist = t.history(period="1y")
        if hist.empty or len(hist) < 30:
            return None, ""

        close = hist['Close']
        high = hist['High']
        low = hist['Low']
        volume = hist['Volume']
        current = float(close.iloc[-1])

        # SMA
        sma_20 = float(close.rolling(20).mean().iloc[-1]) if len(close) >= 20 else None
        sma_50 = float(close.rolling(50).mean().iloc[-1]) if len(close) >= 50 else None
        sma_200 = float(close.rolling(200).mean().iloc[-1]) if len(close) >= 200 else None

        # EMA
        ema_12 = float(close.ewm(span=12).mean().iloc[-1])
        ema_26 = float(close.ewm(span=26).mean().iloc[-1])

        # RSI 14
        delta = close.diff()
        gain = delta.where(delta > 0, 0).rolling(14).mean()
        loss = (-delta.where(delta < 0, 0)).rolling(14).mean()
        rs = gain / loss
        rsi_series = 100 - (100 / (1 + rs))
        rsi_14 = float(rsi_series.iloc[-1]) if not rsi_series.empty else None

        # MACD
        macd_line = ema_12 - ema_26
        macd_signal_series = close.ewm(span=12).mean() - close.ewm(span=26).mean()
        macd_signal = float(macd_signal_series.ewm(span=9).mean().iloc[-1])
        macd_hist = macd_line - macd_signal

        # Bollinger Bands (20, 2)
        bb_mid = sma_20
        bb_std = float(close.rolling(20).std().iloc[-1]) if len(close) >= 20 else 0
        bb_upper = bb_mid + 2 * bb_std if bb_mid else None
        bb_lower = bb_mid - 2 * bb_std if bb_mid else None

        # Volume
        vol_avg = float(volume.rolling(20).mean().iloc[-1]) if len(volume) >= 20 else None
        vol_current = float(volume.iloc[-1])

        # Support / Resistance (20-day low/high)
        support = float(low.tail(20).min())
        resistance = float(high.tail(20).max())

        # ATR 14
        tr = np.maximum(high - low, np.abs(high - close.shift(1)), np.abs(low - close.shift(1)))
        atr_14 = float(tr.rolling(14).mean().iloc[-1]) if len(tr) >= 14 else None

        indicators = TechnicalIndicators(
            sma_20=round(sma_20, 2) if sma_20 else None,
            sma_50=round(sma_50, 2) if sma_50 else None,
            sma_200=round(sma_200, 2) if sma_200 else None,
            ema_12=round(ema_12, 2),
            ema_26=round(ema_26, 2),
            rsi_14=round(rsi_14, 2) if rsi_14 else None,
            macd=round(macd_line, 4),
            macd_signal=round(macd_signal, 4),
            macd_histogram=round(macd_hist, 4),
            bollinger_upper=round(bb_upper, 2) if bb_upper else None,
            bollinger_middle=round(bb_mid, 2) if bb_mid else None,
            bollinger_lower=round(bb_lower, 2) if bb_lower else None,
            current_price=round(current, 2),
            volume_avg_20=round(vol_avg, 0) if vol_avg else None,
            volume_current=round(vol_current, 0),
            support=round(support, 2),
            resistance=round(resistance, 2),
            atr_14=round(atr_14, 2) if atr_14 else None
        )

        # Build context string for AI
        def fmt(val, decimals=2):
            return f"{val:.{decimals}f}" if val is not None else "N/A"

        ctx = f"""--- ANALYSE TECHNIQUE ({ticker}) ---
Prix actuel: {fmt(current)}
SMA 20: {fmt(sma_20)} | SMA 50: {fmt(sma_50)} | SMA 200: {fmt(sma_200)}
EMA 12: {fmt(ema_12)} | EMA 26: {fmt(ema_26)}
RSI (14): {fmt(rsi_14, 1)} {'(SURACHAT >70)' if rsi_14 and rsi_14 > 70 else '(SURVENTE <30)' if rsi_14 and rsi_14 < 30 else ''}
MACD: {fmt(macd_line, 4)} | Signal: {fmt(macd_signal, 4)} | Histogramme: {fmt(macd_hist, 4)} {'(HAUSSIER)' if macd_hist > 0 else '(BAISSIER)'}
Bollinger: Haut {fmt(bb_upper)} | Milieu {fmt(bb_mid)} | Bas {fmt(bb_lower)}
Support (20j): {fmt(support)} | Résistance (20j): {fmt(resistance)}
ATR (14): {fmt(atr_14)}
Volume actuel: {vol_current:,.0f} | Volume moyen 20j: {fmt(vol_avg, 0) if vol_avg else 'N/A'}
Position prix vs SMA: {'Au-dessus SMA50' if sma_50 and current > sma_50 else 'En-dessous SMA50' if sma_50 else 'N/A'} | {'Au-dessus SMA200' if sma_200 and current > sma_200 else 'En-dessous SMA200' if sma_200 else 'N/A'}
"""
        return indicators, ctx

    except Exception as e:
        logger.warning(f"Technical analysis failed for {ticker}: {e}")
        return None, ""


def calculate_technical_score(indicators: TechnicalIndicators) -> int:
    """Calculate objective technical score (1-10) from indicators"""
    if not indicators or not indicators.current_price:
        return 5

    score = 5.0  # neutral base
    price = indicators.current_price

    # SMA signals (+/- 0.5 each)
    if indicators.sma_20 and price > indicators.sma_20:
        score += 0.4
    elif indicators.sma_20:
        score -= 0.4
    if indicators.sma_50 and price > indicators.sma_50:
        score += 0.5
    elif indicators.sma_50:
        score -= 0.5
    if indicators.sma_200 and price > indicators.sma_200:
        score += 0.6
    elif indicators.sma_200:
        score -= 0.6

    # RSI signal (+/- 1)
    if indicators.rsi_14:
        if indicators.rsi_14 < 30:
            score += 1.0  # oversold = buy signal
        elif indicators.rsi_14 < 40:
            score += 0.5
        elif indicators.rsi_14 > 70:
            score -= 1.0  # overbought = sell signal
        elif indicators.rsi_14 > 60:
            score -= 0.3

    # MACD signal (+/- 0.8)
    if indicators.macd_histogram:
        if indicators.macd_histogram > 0:
            score += 0.8
        else:
            score -= 0.8

    # Bollinger position (+/- 0.5)
    if indicators.bollinger_lower and indicators.bollinger_upper:
        bb_range = indicators.bollinger_upper - indicators.bollinger_lower
        if bb_range > 0:
            position = (price - indicators.bollinger_lower) / bb_range
            if position < 0.2:
                score += 0.7  # near lower band = buy
            elif position > 0.8:
                score -= 0.5  # near upper band

    # Volume signal (+/- 0.4)
    if indicators.volume_avg_20 and indicators.volume_current:
        vol_ratio = indicators.volume_current / indicators.volume_avg_20
        if vol_ratio > 1.5:
            score += 0.4  # high volume confirms trend
        elif vol_ratio < 0.5:
            score -= 0.3

    # Support proximity (+0.3)
    if indicators.support and price:
        dist_support = (price - indicators.support) / price
        if dist_support < 0.02:
            score += 0.5  # very close to support

    return max(1, min(10, round(score)))

# ============ LIVE MARKET DATA HELPER ============

async def fetch_live_context(ticker: str, asset_type: str) -> str:
    """Fetch live market data (yfinance) + web search (DuckDuckGo) for AI context"""
    context_parts = []

    # 1. yfinance data
    try:
        import yfinance as yf
        t = yf.Ticker(ticker)
        info = t.info
        if info and info.get("regularMarketPrice"):
            price_section = f"--- DONNÉES DE MARCHÉ EN TEMPS RÉEL ({ticker}) ---\n"
            price_section += f"Prix actuel: {info.get('regularMarketPrice', 'N/A')} {info.get('currency', '')}\n"
            price_section += f"Variation jour: {info.get('regularMarketChangePercent', 'N/A')}%\n"
            price_section += f"Volume: {info.get('regularMarketVolume', 'N/A')}\n"
            price_section += f"Capitalisation: {info.get('marketCap', 'N/A')}\n"
            price_section += f"P/E Ratio: {info.get('trailingPE', 'N/A')}\n"
            price_section += f"52 semaines: {info.get('fiftyTwoWeekLow', 'N/A')} - {info.get('fiftyTwoWeekHigh', 'N/A')}\n"
            price_section += f"Moyenne 50j: {info.get('fiftyDayAverage', 'N/A')}\n"
            price_section += f"Moyenne 200j: {info.get('twoHundredDayAverage', 'N/A')}\n"
            if info.get("dividendYield"):
                price_section += f"Rendement dividende: {round(info['dividendYield'] * 100, 2)}%\n"
            if info.get("recommendationKey"):
                price_section += f"Recommandation analystes: {info['recommendationKey']}\n"
            if info.get("targetMeanPrice"):
                price_section += f"Objectif de prix moyen: {info['targetMeanPrice']} {info.get('currency', '')}\n"
            context_parts.append(price_section)

        # Recent news from yfinance
        news = t.news
        if news:
            news_section = "--- ACTUALITÉS RÉCENTES ---\n"
            for n in news[:5]:
                content = n.get("content", {})
                title = content.get("title", "")
                summary = content.get("summary", "")
                pub_date = content.get("pubDate", "")
                if title:
                    news_section += f"• {title}"
                    if pub_date:
                        news_section += f" ({pub_date})"
                    news_section += "\n"
                    if summary:
                        news_section += f"  {summary[:200]}\n"
            context_parts.append(news_section)
    except Exception as e:
        logger.warning(f"yfinance data fetch failed for {ticker}: {e}")

    # 2. Web search via DuckDuckGo
    try:
        from ddgs import DDGS
        query = f"{ticker} stock analyst consensus recommendation {datetime.now().strftime('%Y')}"
        if asset_type == "crypto":
            query = f"{ticker} crypto price prediction analysis {datetime.now().strftime('%Y')}"
        elif asset_type == "etf":
            query = f"{ticker} ETF analysis recommendation {datetime.now().strftime('%Y')}"

        ddgs = DDGS()
        results = list(ddgs.text(query, max_results=5))

        if results:
            web_section = "--- RÉSULTATS DE RECHERCHE WEB ---\n"
            for r in results:
                web_section += f"• {r.get('title', '')}\n"
                web_section += f"  {r.get('body', '')[:300]}\n"
                web_section += f"  Source: {r.get('href', '')}\n\n"
            context_parts.append(web_section)
    except Exception as e:
        logger.warning(f"Web search failed for {ticker}: {e}")

    return "\n".join(context_parts) if context_parts else ""


async def fetch_market_context(asset_type: str, regulation: str, horizon: str) -> str:
    """Fetch deep market context with diverse, targeted searches for original picks"""
    context_parts = []

    try:
        from ddgs import DDGS

        reg_map = {"us": "US", "eu": "European", "tout": ""}
        reg = reg_map.get(regulation, "")
        month_year = datetime.now().strftime('%B %Y')
        year = datetime.now().strftime('%Y')

        if asset_type == "action":
            queries = [
                f"undervalued {reg} stocks strong buy analyst upgrade {month_year}",
                f"{reg} small cap mid cap stocks strongest buy consensus {year}",
                f"best hidden gem {reg} stocks insider buying {year}",
                f"highest analyst price target upside {reg} stocks {month_year}",
            ]
        else:  # etf
            queries = [
                f"best {reg} ETF strong inflows analyst buy {month_year}",
                f"top {reg} sector thematic ETF outperform {year}",
                f"undervalued {reg} ETF highest morningstar rating {year}",
            ]

        all_results = []
        ddgs = DDGS()
        for q in queries:
            try:
                results = list(ddgs.text(q, max_results=5))
                all_results.extend(results)
            except Exception:
                pass

        if all_results:
            web_section = "--- RÉSULTATS DE RECHERCHE WEB (ANALYSES APPROFONDIES) ---\n"
            seen = set()
            for r in all_results:
                title = r.get('title', '')
                if title not in seen:
                    seen.add(title)
                    web_section += f"• {title}\n"
                    web_section += f"  {r.get('body', '')[:500]}\n"
                    web_section += f"  Source: {r.get('href', '')}\n\n"
            context_parts.append(web_section)
    except Exception as e:
        logger.warning(f"Market web search failed: {e}")

    return "\n".join(context_parts) if context_parts else "Utilise tes connaissances des marchés financiers pour recommander les meilleurs titres."

# ============ CONSENSUS ROUTES ============

@consensus_router.post("/search", response_model=ConsensusResult)
async def search_consensus(
    consensus_request: ConsensusRequest,
    user: dict = Depends(get_current_user)
):
    """Generate financial consensus using AI with web search"""
    from emergentintegrations.llm.chat import LlmChat, UserMessage
    
    # Map asset types to French labels
    asset_labels = {
        "action": "Action",
        "etf": "ETF (Exchange Traded Fund)",
        "crypto": "Cryptomonnaie",
        "obligation": "Obligation"
    }
    
    timeframe_labels = {
        "court_terme": "Court terme (1-3 mois)",
        "moyen_terme": "Moyen terme (6-12 mois)",
        "long_terme": "Long terme (2-5 ans)"
    }
    
    # Configure LLM based on model selection
    model_configs = {
        "gpt-5.2": ("openai", "gpt-5.2"),
        "gemini-3-flash": ("gemini", "gemini-3-flash-preview"),
        "claude-sonnet-4.5": ("anthropic", "claude-sonnet-4-5-20250929")
    }
    
    provider, model_name = model_configs.get(consensus_request.model, ("openai", "gpt-5.2"))
    
    system_prompt = """Tu es un analyste financier expert spécialisé dans l'évaluation de la FORCE DU CONSENSUS ACHETEUR sur les titres financiers.

Ton objectif : déterminer à quel point le consensus de marché est favorable à l'ACHAT de ce titre, en te basant UNIQUEMENT sur les DONNÉES DE MARCHÉ EN TEMPS RÉEL et les RÉSULTATS DE RECHERCHE WEB fournis.

Tu dois évaluer la FORCE DU CONSENSUS ACHETEUR sur une échelle :
- ACHETER_FORT : Consensus très fort à l'achat (analystes majoritairement "strong buy", prix bien sous l'objectif, momentum positif, actualités favorables)
- ACHETER : Consensus favorable à l'achat (majorité d'analystes positifs, potentiel de hausse)
- CONSERVER : Consensus neutre, pas de signal d'achat clair
- VENDRE : Consensus défavorable, signaux négatifs dominants
- VENDRE_FORT : Consensus très négatif, risques majeurs identifiés

Le SCORE MARCHÉ (1-10) mesure la force du consensus acheteur basé sur les FONDAMENTAUX et le MARCHÉ (avis analystes, actualités, objectifs de prix, tendances) :
- 8-10 (ELEVE) : Fort consensus acheteur — analystes unanimes, prix sous objectif >15%, actualités très favorables
- 5-7 (MOYEN) : Consensus modéré — signaux mixtes, potentiel limité
- 1-4 (FAIBLE) : Faible consensus acheteur — peu de signaux positifs

NOTE : Le score technique sera calculé séparément par algorithme. Toi, tu ne fournis QUE le score_market basé sur l'analyse de marché/fondamentale.

Réponds en JSON :
{
    "consensus": "Analyse détaillée de la force du consensus acheteur avec données chiffrées",
    "recommendation": "ACHETER_FORT | ACHETER | CONSERVER | VENDRE | VENDRE_FORT",
    "confidence": "ELEVE | MOYEN | FAIBLE",
    "score_market": 8,
    "key_points": ["point 1 avec données chiffrées", "point 2", "point 3", "point 4"],
    "sources": ["source 1", "source 2", "source 3"]
}

IMPORTANT: Base ton analyse UNIQUEMENT sur les données réelles fournies. Le champ 'score_market' est un entier de 1 à 10."""

    # Fetch live context + technical indicators
    live_context = await fetch_live_context(consensus_request.ticker, consensus_request.asset_type)
    tech_indicators, tech_context = calculate_technical_indicators(consensus_request.ticker)

    chat = LlmChat(
        api_key=EMERGENT_LLM_KEY,
        session_id=f"consensus_{uuid.uuid4().hex[:8]}",
        system_message=system_prompt
    ).with_model(provider, model_name)
    
    user_prompt = f"""Évalue la FORCE DU CONSENSUS ACHETEUR pour ce titre :

- Ticker/Nom: {consensus_request.ticker}
- Type d'actif: {asset_labels.get(consensus_request.asset_type, consensus_request.asset_type)}
- Horizon d'investissement: {timeframe_labels.get(consensus_request.timeframe, consensus_request.timeframe)}

{tech_context}

{live_context}

Analyse les indicateurs techniques ET les données fondamentales ci-dessus. Attribue un score de 1 à 10 et justifie avec les données réelles."""

    try:
        user_message = UserMessage(text=user_prompt)
        response_text = await chat.send_message(user_message)
        
        # Parse response
        import json
        import re
        
        # Try to extract JSON from response
        json_match = re.search(r'\{[\s\S]*\}', response_text)
        if json_match:
            result_data = json.loads(json_match.group())
        else:
            # Fallback if no JSON found
            result_data = {
                "consensus": response_text,
                "recommendation": "CONSERVER",
                "confidence": "MOYEN",
                "key_points": ["Analyse en cours", "Données partielles disponibles"],
                "sources": ["Analyse IA"]
            }
        
        search_id = f"search_{uuid.uuid4().hex[:12]}"
        tech_score = calculate_technical_score(tech_indicators) if tech_indicators else None
        
        # Store in database
        search_doc = {
            "id": search_id,
            "user_id": user["user_id"],
            "ticker": consensus_request.ticker,
            "asset_type": consensus_request.asset_type,
            "timeframe": consensus_request.timeframe,
            "model": consensus_request.model,
            "consensus": result_data.get("consensus", ""),
            "recommendation": result_data.get("recommendation", "CONSERVER"),
            "confidence": result_data.get("confidence", "MOYEN"),
            "score_market": result_data.get("score_market"),
            "score_technical": tech_score,
            "key_points": result_data.get("key_points", []),
            "sources": result_data.get("sources", []),
            "created_at": datetime.now(timezone.utc).isoformat()
        }
        
        await db.consensus_searches.insert_one(search_doc)
        
        return ConsensusResult(
            id=search_id,
            ticker=consensus_request.ticker,
            asset_type=consensus_request.asset_type,
            timeframe=consensus_request.timeframe,
            model=consensus_request.model,
            consensus=result_data.get("consensus", ""),
            recommendation=result_data.get("recommendation", "CONSERVER"),
            confidence=result_data.get("confidence", "MOYEN"),
            score_market=result_data.get("score_market"),
            score_technical=tech_score,
            key_points=result_data.get("key_points", []),
            sources=result_data.get("sources", []),
            technical=tech_indicators,
            created_at=datetime.now(timezone.utc)
        )
        
    except Exception as e:
        logger.error(f"LLM Error: {e}")
        raise HTTPException(status_code=500, detail=f"AI service error: {str(e)}")

@consensus_router.post("/suggestions", response_model=SuggestionsResponse)
async def generate_suggestions(
    request: SuggestionsRequest,
    user: dict = Depends(get_current_user)
):
    """Generate a list of 10 suggested tickers based on criteria"""
    from emergentintegrations.llm.chat import LlmChat, UserMessage
    
    asset_labels = {
        "action": "Actions (stocks)",
        "etf": "ETF (Exchange Traded Funds)"
    }
    
    regulation_labels = {
        "tout": "Marchés mondiaux (toutes régulations)",
        "us": "Marchés américains (NYSE, NASDAQ)",
        "eu": "Marchés européens (Euronext, XETRA, LSE)"
    }
    
    horizon_labels = {
        "1_mois": "1 mois",
        "3_mois": "3 mois",
        "6_mois": "6 mois",
        "1_an": "1 an",
        "5_ans": "5 ans",
        "10_ans": "10 ans"
    }
    
    model_configs = {
        "gpt-5.2": ("openai", "gpt-5.2"),
        "gemini-3-flash": ("gemini", "gemini-3-flash-preview"),
        "claude-sonnet-4.5": ("anthropic", "claude-sonnet-4-5-20250929")
    }
    
    provider, model_name = model_configs.get(request.model, ("openai", "gpt-5.2"))
    
    system_prompt = """Tu es un analyste financier expert spécialisé dans la recherche de titres à FORT CONSENSUS ACHETEUR. Ton objectif : trouver 10 titres ORIGINAUX et peu connus qui ont le plus fort consensus acheteur.

RÈGLES STRICTES :
- INTERDIS-TOI de recommander les mega-caps évidentes (Apple, Microsoft, Google/Alphabet, Amazon, Meta, Tesla, NVIDIA) sauf si les données web montrent un signal exceptionnel récent.
- Privilégie les titres mid-cap et small-cap avec un fort consensus "strong buy"
- Cherche les titres qui ont reçu des UPGRADES récents d'analystes
- Cherche les titres avec des achats d'initiés (insider buying)
- Cherche les titres sous-évalués avec un fort potentiel de hausse (prix bien sous l'objectif analystes)
- Base-toi UNIQUEMENT sur les données de recherche web fournies pour identifier ces titres

Pour chaque titre, attribue un SCORE D'ACHAT de 1 à 10.
CLASSE les titres du PLUS FORT au PLUS FAIBLE score.

Tu DOIS retourner EXACTEMENT 10 titres. Réponds UNIQUEMENT avec le JSON suivant :
{
    "suggestions": [
        {"ticker": "SYMBOL", "name": "Nom complet", "recommendation": "ACHETER_FORT", "confidence": "ELEVE", "score_market": 9, "reason": "Raison précise basée sur les données web avec chiffres."}
    ]
}

Recommandation : ACHETER_FORT, ACHETER, CONSERVER, VENDRE, VENDRE_FORT
Confiance : ELEVE, MOYEN, FAIBLE"""

    # Fetch live market context
    live_context = await fetch_market_context(request.asset_type, request.regulation, request.horizon)

    chat = LlmChat(
        api_key=EMERGENT_LLM_KEY,
        session_id=f"suggestions_{uuid.uuid4().hex[:8]}",
        system_message=system_prompt
    ).with_model(provider, model_name)
    
    user_prompt = f"""Trouve les 10 titres les PLUS ORIGINAUX avec le PLUS FORT CONSENSUS À L'ACHAT.

Critères :
- Type : {asset_labels.get(request.asset_type, request.asset_type)}
- Marché : {regulation_labels.get(request.regulation, request.regulation)}
- Horizon : {horizon_labels.get(request.horizon, request.horizon)}

Voici les résultats de recherches approfondies sur le web (upgrades analystes, achats d'initiés, titres sous-évalués, small/mid caps) :

{live_context}

IMPORTANT :
- Identifie les VRAIS tickers mentionnés dans les articles web ci-dessus
- NE recommande PAS Apple, Microsoft, Google/Alphabet, Amazon, Meta, Tesla sauf signal exceptionnel dans les données
- Privilégie les mid-caps et small-caps avec consensus "strong buy"
- Si les articles ne contiennent pas assez de tickers explicites, complète la liste avec des titres que tu connais qui correspondent aux MÊMES critères (sous-évalués, upgrades récents, achats d'initiés, mid/small cap, fort consensus)
- Chaque titre DOIT avoir un ticker valide (pas de "N/A" ou "TBD")
- Retourne EXACTEMENT 10 titres en JSON, classés par score décroissant"""

    try:
        user_message = UserMessage(text=user_prompt)
        response_text = await chat.send_message(user_message)
        
        import json
        import re
        
        json_match = re.search(r'\{[\s\S]*\}', response_text)
        if json_match:
            parsed_json = json_match.group()
            result_data = json.loads(parsed_json)
        else:
            result_data = {"suggestions": []}
        
        suggestions = []
        for item in result_data.get("suggestions", [])[:10]:
            ticker_val = item.get("ticker", "").strip().upper()
            if not ticker_val or ticker_val in ("N/A", "TBD", ""):
                continue
            # Calculate technical indicators for each ticker
            item_tech, _ = calculate_technical_indicators(ticker_val)
            item_tech_score = calculate_technical_score(item_tech) if item_tech else None
            suggestions.append(SuggestedTicker(
                ticker=ticker_val,
                name=item.get("name", "Unknown"),
                recommendation=item.get("recommendation", "CONSERVER"),
                confidence=item.get("confidence", "MOYEN"),
                score_market=item.get("score_market"),
                score_technical=item_tech_score,
                reason=item.get("reason", ""),
                technical=item_tech
            ))
        
        # Filter suggestions based on minimum scores
        filtered_suggestions = []
        for s in suggestions:
            score_m = s.score_market if s.score_market is not None else 0
            score_t = s.score_technical if s.score_technical is not None else 0
            if score_m >= request.min_score_market and score_t >= request.min_score_technical:
                filtered_suggestions.append(s)
        
        # If filtering removed all results, return original list with a warning
        if len(filtered_suggestions) == 0 and len(suggestions) > 0:
            # Keep suggestions that at least meet one criterion
            filtered_suggestions = [s for s in suggestions 
                if (s.score_market or 0) >= request.min_score_market or (s.score_technical or 0) >= request.min_score_technical]
            if len(filtered_suggestions) == 0:
                filtered_suggestions = suggestions  # Fallback to all results
        
        suggestion_id = f"sugg_{uuid.uuid4().hex[:12]}"
        
        # Store in database
        suggestion_doc = {
            "id": suggestion_id,
            "user_id": user["user_id"],
            "asset_type": request.asset_type,
            "regulation": request.regulation,
            "horizon": request.horizon,
            "model": request.model,
            "min_score_market": request.min_score_market,
            "min_score_technical": request.min_score_technical,
            "suggestions": [s.model_dump() for s in filtered_suggestions],
            "created_at": datetime.now(timezone.utc).isoformat()
        }
        
        await db.suggestions.insert_one(suggestion_doc)
        
        return SuggestionsResponse(
            id=suggestion_id,
            asset_type=request.asset_type,
            regulation=request.regulation,
            horizon=request.horizon,
            model=request.model,
            suggestions=filtered_suggestions,
            created_at=datetime.now(timezone.utc)
        )
        
    except Exception as e:
        logger.error(f"Suggestions Error: {e}")
        raise HTTPException(status_code=500, detail=f"AI service error: {str(e)}")

# ============ COMPARE MODELS ============

async def _call_single_model(model_key: str, ticker: str, asset_type: str, timeframe: str, live_context: str) -> CompareModelResult:
    """Call a single AI model for consensus - used for parallel comparison"""
    from emergentintegrations.llm.chat import LlmChat, UserMessage
    import json
    import re

    asset_labels = {
        "action": "Action",
        "etf": "ETF (Exchange Traded Fund)",
        "crypto": "Cryptomonnaie",
        "obligation": "Obligation"
    }
    timeframe_labels = {
        "court_terme": "Court terme (1-3 mois)",
        "moyen_terme": "Moyen terme (6-12 mois)",
        "long_terme": "Long terme (2-5 ans)"
    }
    model_configs = {
        "gpt-5.2": ("openai", "gpt-5.2"),
        "gemini-3-flash": ("gemini", "gemini-3-flash-preview"),
        "claude-sonnet-4.5": ("anthropic", "claude-sonnet-4-5-20250929")
    }

    provider, model_name = model_configs.get(model_key, ("openai", "gpt-5.2"))

    system_prompt = """Tu es un analyste financier expert spécialisé dans l'évaluation de la FORCE DU CONSENSUS ACHETEUR.

Ton objectif : déterminer à quel point le consensus de marché est favorable à l'ACHAT de ce titre.

Le SCORE MARCHÉ (1-10) mesure la force du consensus acheteur basé sur les fondamentaux et le marché :
- 8-10 (ELEVE) : Fort consensus acheteur
- 5-7 (MOYEN) : Consensus modéré
- 1-4 (FAIBLE) : Faible consensus acheteur

Réponds en JSON :
{
    "consensus": "Analyse de la force du consensus acheteur (3-5 phrases avec données chiffrées)",
    "recommendation": "ACHETER_FORT | ACHETER | CONSERVER | VENDRE | VENDRE_FORT",
    "confidence": "ELEVE | MOYEN | FAIBLE",
    "score_market": 8,
    "key_points": ["point 1", "point 2", "point 3"],
    "sources": ["source 1", "source 2"]
}

IMPORTANT: Base ton analyse UNIQUEMENT sur les données réelles fournies."""

    try:
        chat = LlmChat(
            api_key=EMERGENT_LLM_KEY,
            session_id=f"compare_{model_key}_{uuid.uuid4().hex[:8]}",
            system_message=system_prompt
        ).with_model(provider, model_name)

        user_prompt = f"""Évalue la FORCE DU CONSENSUS ACHETEUR pour ce titre :
- Ticker: {ticker}
- Type: {asset_labels.get(asset_type, asset_type)}
- Horizon: {timeframe_labels.get(timeframe, timeframe)}

{live_context}

Est-ce que ce titre a un FORT consensus à l'achat ? Score de 1 à 10 avec justification basée sur les données réelles."""

        response_text = await chat.send_message(UserMessage(text=user_prompt))

        json_match = re.search(r'\{[\s\S]*\}', response_text)
        if json_match:
            result_data = json.loads(json_match.group())
        else:
            result_data = {
                "consensus": response_text[:500],
                "recommendation": "CONSERVER",
                "confidence": "MOYEN",
                "key_points": ["Analyse partielle"],
                "sources": ["Analyse IA"]
            }

        return CompareModelResult(
            model=model_key,
            consensus=result_data.get("consensus", ""),
            recommendation=result_data.get("recommendation", "CONSERVER"),
            confidence=result_data.get("confidence", "MOYEN"),
            score_market=result_data.get("score_market"),
            key_points=result_data.get("key_points", []),
            sources=result_data.get("sources", [])
        )
    except Exception as e:
        logger.error(f"Compare model {model_key} error: {e}")
        return CompareModelResult(
            model=model_key,
            consensus="",
            recommendation="CONSERVER",
            confidence="MOYEN",
            score_market=None,
            key_points=[],
            sources=[],
            error=str(e)
        )

@consensus_router.post("/compare", response_model=CompareResponse)
async def compare_models(
    request: CompareRequest,
    user: dict = Depends(get_current_user)
):
    """Compare all 3 AI models on the same ticker in parallel"""
    models = ["gpt-5.2", "gemini-3-flash", "claude-sonnet-4.5"]

    # Fetch live context + technical indicators once, share across all 3 models
    live_context = await fetch_live_context(request.ticker, request.asset_type)
    tech_indicators, tech_context = calculate_technical_indicators(request.ticker)
    combined_context = f"{tech_context}\n{live_context}" if tech_context else live_context

    results = await asyncio.gather(
        *[_call_single_model(m, request.ticker, request.asset_type, request.timeframe, combined_context) for m in models]
    )

    compare_id = f"cmp_{uuid.uuid4().hex[:12]}"
    now = datetime.now(timezone.utc)
    tech_score = calculate_technical_score(tech_indicators) if tech_indicators else None

    # Store each result as a search too
    for r in results:
        if not r.error:
            search_doc = {
                "id": f"search_{uuid.uuid4().hex[:12]}",
                "user_id": user["user_id"],
                "ticker": request.ticker,
                "asset_type": request.asset_type,
                "timeframe": request.timeframe,
                "model": r.model,
                "consensus": r.consensus,
                "recommendation": r.recommendation,
                "confidence": r.confidence,
                "score_market": r.score_market,
                "score_technical": tech_score,
                "key_points": r.key_points,
                "sources": r.sources,
                "created_at": now.isoformat()
            }
            await db.consensus_searches.insert_one(search_doc)

    return CompareResponse(
        id=compare_id,
        ticker=request.ticker,
        asset_type=request.asset_type,
        timeframe=request.timeframe,
        results=list(results),
        technical=tech_indicators,
        score_technical=tech_score,
        created_at=now
    )

@consensus_router.get("/history", response_model=List[SearchHistoryItem])
async def get_search_history(
    user: dict = Depends(get_current_user),
    limit: int = 50
):
    """Get user's search history"""
    searches = await db.consensus_searches.find(
        {"user_id": user["user_id"]},
        {"_id": 0, "consensus": 0, "key_points": 0, "sources": 0}
    ).sort("created_at", -1).limit(limit).to_list(limit)
    
    result = []
    for search in searches:
        created_at = search["created_at"]
        if isinstance(created_at, str):
            created_at = datetime.fromisoformat(created_at)
        
        result.append(SearchHistoryItem(
            id=search["id"],
            ticker=search["ticker"],
            asset_type=search["asset_type"],
            timeframe=search["timeframe"],
            model=search["model"],
            recommendation=search["recommendation"],
            confidence=search["confidence"],
            score_market=search.get("score_market", search.get("score")),
            score_technical=search.get("score_technical"),
            created_at=created_at
        ))
    
    return result

@consensus_router.get("/search/{search_id}", response_model=ConsensusResult)
async def get_search_detail(
    search_id: str,
    user: dict = Depends(get_current_user)
):
    """Get detailed search result"""
    search_doc = await db.consensus_searches.find_one(
        {"id": search_id, "user_id": user["user_id"]},
        {"_id": 0}
    )
    
    if not search_doc:
        raise HTTPException(status_code=404, detail="Search not found")
    
    created_at = search_doc["created_at"]
    if isinstance(created_at, str):
        created_at = datetime.fromisoformat(created_at)
    
    return ConsensusResult(
        id=search_doc["id"],
        ticker=search_doc["ticker"],
        asset_type=search_doc["asset_type"],
        timeframe=search_doc["timeframe"],
        model=search_doc["model"],
        consensus=search_doc["consensus"],
        recommendation=search_doc["recommendation"],
        confidence=search_doc["confidence"],
        score_market=search_doc.get("score_market", search_doc.get("score")),
        score_technical=search_doc.get("score_technical"),
        key_points=search_doc["key_points"],
        sources=search_doc["sources"],
        created_at=created_at
    )

@consensus_router.delete("/search/{search_id}")
async def delete_search(
    search_id: str,
    user: dict = Depends(get_current_user)
):
    """Delete a search from history"""
    result = await db.consensus_searches.delete_one(
        {"id": search_id, "user_id": user["user_id"]}
    )
    
    if result.deleted_count == 0:
        raise HTTPException(status_code=404, detail="Search not found")
    
    return {"message": "Search deleted successfully"}

# ============ WATCHLIST ROUTES ============

@consensus_router.get("/watchlist", response_model=List[WatchlistItem])
async def get_watchlist(user: dict = Depends(get_current_user)):
    """Get user's watchlist"""
    items = await db.watchlist.find(
        {"user_id": user["user_id"]},
        {"_id": 0}
    ).sort("created_at", -1).to_list(100)
    
    result = []
    for item in items:
        created_at = item["created_at"]
        if isinstance(created_at, str):
            created_at = datetime.fromisoformat(created_at)
        
        last_updated = item.get("last_updated")
        if last_updated and isinstance(last_updated, str):
            last_updated = datetime.fromisoformat(last_updated)
        
        result.append(WatchlistItem(
            id=item["id"],
            ticker=item["ticker"],
            asset_type=item["asset_type"],
            timeframe=item["timeframe"],
            last_recommendation=item.get("last_recommendation"),
            last_confidence=item.get("last_confidence"),
            last_updated=last_updated,
            created_at=created_at
        ))
    
    return result

@consensus_router.post("/watchlist", response_model=WatchlistItem)
async def add_to_watchlist(
    item: WatchlistCreate,
    user: dict = Depends(get_current_user)
):
    """Add a ticker to watchlist"""
    # Check if already in watchlist
    existing = await db.watchlist.find_one(
        {"user_id": user["user_id"], "ticker": item.ticker.upper(), "asset_type": item.asset_type},
        {"_id": 0}
    )
    
    if existing:
        raise HTTPException(status_code=400, detail="Déjà dans la watchlist")
    
    watchlist_id = f"watch_{uuid.uuid4().hex[:12]}"
    
    # Get latest consensus if available
    latest_search = await db.consensus_searches.find_one(
        {"user_id": user["user_id"], "ticker": item.ticker.upper()},
        {"_id": 0}
    )
    
    watchlist_doc = {
        "id": watchlist_id,
        "user_id": user["user_id"],
        "ticker": item.ticker.upper(),
        "asset_type": item.asset_type,
        "timeframe": item.timeframe,
        "last_recommendation": latest_search.get("recommendation") if latest_search else None,
        "last_confidence": latest_search.get("confidence") if latest_search else None,
        "last_updated": latest_search.get("created_at") if latest_search else None,
        "created_at": datetime.now(timezone.utc).isoformat()
    }
    
    await db.watchlist.insert_one(watchlist_doc)
    
    return WatchlistItem(
        id=watchlist_id,
        ticker=item.ticker.upper(),
        asset_type=item.asset_type,
        timeframe=item.timeframe,
        last_recommendation=watchlist_doc.get("last_recommendation"),
        last_confidence=watchlist_doc.get("last_confidence"),
        last_updated=None,
        created_at=datetime.now(timezone.utc)
    )

@consensus_router.delete("/watchlist/{watchlist_id}")
async def remove_from_watchlist(
    watchlist_id: str,
    user: dict = Depends(get_current_user)
):
    """Remove a ticker from watchlist"""
    result = await db.watchlist.delete_one(
        {"id": watchlist_id, "user_id": user["user_id"]}
    )
    
    if result.deleted_count == 0:
        raise HTTPException(status_code=404, detail="Watchlist item not found")
    
    return {"message": "Removed from watchlist"}

@consensus_router.post("/watchlist/{watchlist_id}/refresh", response_model=ConsensusResult)
async def refresh_watchlist_item(
    watchlist_id: str,
    model: str = "gpt-5.2",
    user: dict = Depends(get_current_user)
):
    """Refresh consensus for a watchlist item"""
    from emergentintegrations.llm.chat import LlmChat, UserMessage
    
    # Get watchlist item
    item = await db.watchlist.find_one(
        {"id": watchlist_id, "user_id": user["user_id"]},
        {"_id": 0}
    )
    
    if not item:
        raise HTTPException(status_code=404, detail="Watchlist item not found")
    
    # Generate new consensus
    asset_labels = {
        "action": "Action",
        "etf": "ETF (Exchange Traded Fund)",
        "crypto": "Cryptomonnaie",
        "obligation": "Obligation"
    }
    
    timeframe_labels = {
        "court_terme": "Court terme (1-3 mois)",
        "moyen_terme": "Moyen terme (6-12 mois)",
        "long_terme": "Long terme (2-5 ans)"
    }
    
    model_configs = {
        "gpt-5.2": ("openai", "gpt-5.2"),
        "gemini-3-flash": ("gemini", "gemini-3-flash-preview"),
        "claude-sonnet-4.5": ("anthropic", "claude-sonnet-4-5-20250929")
    }
    
    provider, model_name = model_configs.get(model, ("openai", "gpt-5.2"))
    
    system_prompt = """Tu es un analyste financier expert spécialisé dans l'évaluation de la FORCE DU CONSENSUS ACHETEUR.

Évalue la force du consensus acheteur pour ce titre en te basant sur les données réelles fournies.

Le SCORE MARCHÉ (1-10) mesure la force du consensus acheteur basé sur les fondamentaux et le marché :
- 8-10 (ELEVE) : Fort consensus acheteur
- 5-7 (MOYEN) : Consensus modéré
- 1-4 (FAIBLE) : Faible consensus acheteur

Réponds en JSON :
{
    "consensus": "Analyse de la force du consensus acheteur basée sur les données en temps réel",
    "recommendation": "ACHETER_FORT | ACHETER | CONSERVER | VENDRE | VENDRE_FORT",
    "confidence": "ELEVE | MOYEN | FAIBLE",
    "score_market": 8,
    "key_points": ["point 1 avec données chiffrées", "point 2", "point 3", "point 4"],
    "sources": ["source 1", "source 2", "source 3"]
}"""

    # Fetch live context + technical indicators
    live_context = await fetch_live_context(item['ticker'], item['asset_type'])
    tech_indicators, tech_context = calculate_technical_indicators(item['ticker'])
    tech_score = calculate_technical_score(tech_indicators) if tech_indicators else None

    chat = LlmChat(
        api_key=EMERGENT_LLM_KEY,
        session_id=f"watchlist_{uuid.uuid4().hex[:8]}",
        system_message=system_prompt
    ).with_model(provider, model_name)
    
    user_prompt = f"""Évalue la FORCE DU CONSENSUS ACHETEUR pour ce titre :

- Ticker/Nom: {item['ticker']}
- Type d'actif: {asset_labels.get(item['asset_type'], item['asset_type'])}
- Horizon d'investissement: {timeframe_labels.get(item['timeframe'], item['timeframe'])}

{tech_context}

{live_context}

Score de 1 à 10 avec justification basée sur les indicateurs techniques et données réelles."""

    try:
        user_message = UserMessage(text=user_prompt)
        response_text = await chat.send_message(user_message)
        
        import json
        import re
        
        json_match = re.search(r'\{[\s\S]*\}', response_text)
        if json_match:
            result_data = json.loads(json_match.group())
        else:
            result_data = {
                "consensus": response_text,
                "recommendation": "CONSERVER",
                "confidence": "MOYEN",
                "key_points": ["Analyse en cours"],
                "sources": ["Analyse IA"]
            }
        
        search_id = f"search_{uuid.uuid4().hex[:12]}"
        now = datetime.now(timezone.utc)
        
        # Store in searches
        search_doc = {
            "id": search_id,
            "user_id": user["user_id"],
            "ticker": item["ticker"],
            "asset_type": item["asset_type"],
            "timeframe": item["timeframe"],
            "model": model,
            "consensus": result_data.get("consensus", ""),
            "recommendation": result_data.get("recommendation", "CONSERVER"),
            "confidence": result_data.get("confidence", "MOYEN"),
            "score_market": result_data.get("score_market"),
            "score_technical": tech_score,
            "key_points": result_data.get("key_points", []),
            "sources": result_data.get("sources", []),
            "created_at": now.isoformat()
        }
        
        await db.consensus_searches.insert_one(search_doc)
        
        # Update watchlist item
        await db.watchlist.update_one(
            {"id": watchlist_id},
            {"$set": {
                "last_recommendation": result_data.get("recommendation", "CONSERVER"),
                "last_confidence": result_data.get("confidence", "MOYEN"),
                "last_score_market": result_data.get("score_market"),
                "last_score_technical": tech_score,
                "last_updated": now.isoformat()
            }}
        )
        
        return ConsensusResult(
            id=search_id,
            ticker=item["ticker"],
            asset_type=item["asset_type"],
            timeframe=item["timeframe"],
            model=model,
            consensus=result_data.get("consensus", ""),
            recommendation=result_data.get("recommendation", "CONSERVER"),
            confidence=result_data.get("confidence", "MOYEN"),
            score_market=result_data.get("score_market"),
            score_technical=tech_score,
            key_points=result_data.get("key_points", []),
            sources=result_data.get("sources", []),
            technical=tech_indicators,
            created_at=now
        )
        
    except Exception as e:
        logger.error(f"Watchlist refresh error: {e}")
        raise HTTPException(status_code=500, detail=f"AI service error: {str(e)}")

# ============ ROOT ROUTES ============

@api_router.get("/")
async def root():
    return {"message": "Consensus AI API", "version": "1.0.0"}

@api_router.get("/health")
async def health():
    return {"status": "healthy"}

# ============ REGULATED ASSETS ENDPOINTS ============

# European market data - Comprehensive list of major European stocks
EUROPEAN_ASSETS_SEED = [
    # CAC 40 (France)
    {"ticker": "AI.PA", "name": "Air Liquide", "type": "action", "market": "euronext_paris", "country": "FR", "sector": "Chimie", "index_membership": ["CAC40", "SBF120"], "currency": "EUR"},
    {"ticker": "AIR.PA", "name": "Airbus", "type": "action", "market": "euronext_paris", "country": "FR", "sector": "Aérospatial", "index_membership": ["CAC40", "SBF120"], "currency": "EUR"},
    {"ticker": "ALO.PA", "name": "Alstom", "type": "action", "market": "euronext_paris", "country": "FR", "sector": "Industrie", "index_membership": ["CAC40", "SBF120"], "currency": "EUR"},
    {"ticker": "MT.PA", "name": "ArcelorMittal", "type": "action", "market": "euronext_paris", "country": "FR", "sector": "Métallurgie", "index_membership": ["CAC40", "SBF120"], "currency": "EUR"},
    {"ticker": "CS.PA", "name": "AXA", "type": "action", "market": "euronext_paris", "country": "FR", "sector": "Assurance", "index_membership": ["CAC40", "SBF120"], "currency": "EUR"},
    {"ticker": "BNP.PA", "name": "BNP Paribas", "type": "action", "market": "euronext_paris", "country": "FR", "sector": "Banque", "index_membership": ["CAC40", "SBF120"], "currency": "EUR"},
    {"ticker": "EN.PA", "name": "Bouygues", "type": "action", "market": "euronext_paris", "country": "FR", "sector": "Construction", "index_membership": ["CAC40", "SBF120"], "currency": "EUR"},
    {"ticker": "CAP.PA", "name": "Capgemini", "type": "action", "market": "euronext_paris", "country": "FR", "sector": "Technologie", "index_membership": ["CAC40", "SBF120"], "currency": "EUR"},
    {"ticker": "CA.PA", "name": "Carrefour", "type": "action", "market": "euronext_paris", "country": "FR", "sector": "Distribution", "index_membership": ["CAC40", "SBF120"], "currency": "EUR"},
    {"ticker": "ACA.PA", "name": "Crédit Agricole", "type": "action", "market": "euronext_paris", "country": "FR", "sector": "Banque", "index_membership": ["CAC40", "SBF120"], "currency": "EUR"},
    {"ticker": "BN.PA", "name": "Danone", "type": "action", "market": "euronext_paris", "country": "FR", "sector": "Alimentation", "index_membership": ["CAC40", "SBF120"], "currency": "EUR"},
    {"ticker": "DSY.PA", "name": "Dassault Systèmes", "type": "action", "market": "euronext_paris", "country": "FR", "sector": "Technologie", "index_membership": ["CAC40", "SBF120"], "currency": "EUR"},
    {"ticker": "ENGI.PA", "name": "Engie", "type": "action", "market": "euronext_paris", "country": "FR", "sector": "Énergie", "index_membership": ["CAC40", "SBF120"], "currency": "EUR"},
    {"ticker": "EL.PA", "name": "EssilorLuxottica", "type": "action", "market": "euronext_paris", "country": "FR", "sector": "Santé", "index_membership": ["CAC40", "SBF120"], "currency": "EUR"},
    {"ticker": "ERF.PA", "name": "Eurofins Scientific", "type": "action", "market": "euronext_paris", "country": "FR", "sector": "Santé", "index_membership": ["CAC40", "SBF120"], "currency": "EUR"},
    {"ticker": "RMS.PA", "name": "Hermès", "type": "action", "market": "euronext_paris", "country": "FR", "sector": "Luxe", "index_membership": ["CAC40", "SBF120"], "currency": "EUR"},
    {"ticker": "KER.PA", "name": "Kering", "type": "action", "market": "euronext_paris", "country": "FR", "sector": "Luxe", "index_membership": ["CAC40", "SBF120"], "currency": "EUR"},
    {"ticker": "LR.PA", "name": "Legrand", "type": "action", "market": "euronext_paris", "country": "FR", "sector": "Industrie", "index_membership": ["CAC40", "SBF120"], "currency": "EUR"},
    {"ticker": "OR.PA", "name": "L'Oréal", "type": "action", "market": "euronext_paris", "country": "FR", "sector": "Cosmétiques", "index_membership": ["CAC40", "SBF120"], "currency": "EUR"},
    {"ticker": "MC.PA", "name": "LVMH", "type": "action", "market": "euronext_paris", "country": "FR", "sector": "Luxe", "index_membership": ["CAC40", "SBF120"], "currency": "EUR"},
    {"ticker": "ML.PA", "name": "Michelin", "type": "action", "market": "euronext_paris", "country": "FR", "sector": "Automobile", "index_membership": ["CAC40", "SBF120"], "currency": "EUR"},
    {"ticker": "ORA.PA", "name": "Orange", "type": "action", "market": "euronext_paris", "country": "FR", "sector": "Télécoms", "index_membership": ["CAC40", "SBF120"], "currency": "EUR"},
    {"ticker": "RI.PA", "name": "Pernod Ricard", "type": "action", "market": "euronext_paris", "country": "FR", "sector": "Boissons", "index_membership": ["CAC40", "SBF120"], "currency": "EUR"},
    {"ticker": "PUB.PA", "name": "Publicis", "type": "action", "market": "euronext_paris", "country": "FR", "sector": "Communication", "index_membership": ["CAC40", "SBF120"], "currency": "EUR"},
    {"ticker": "RNO.PA", "name": "Renault", "type": "action", "market": "euronext_paris", "country": "FR", "sector": "Automobile", "index_membership": ["CAC40", "SBF120"], "currency": "EUR"},
    {"ticker": "SAF.PA", "name": "Safran", "type": "action", "market": "euronext_paris", "country": "FR", "sector": "Aérospatial", "index_membership": ["CAC40", "SBF120"], "currency": "EUR"},
    {"ticker": "SGO.PA", "name": "Saint-Gobain", "type": "action", "market": "euronext_paris", "country": "FR", "sector": "Matériaux", "index_membership": ["CAC40", "SBF120"], "currency": "EUR"},
    {"ticker": "SAN.PA", "name": "Sanofi", "type": "action", "market": "euronext_paris", "country": "FR", "sector": "Pharmacie", "index_membership": ["CAC40", "SBF120"], "currency": "EUR"},
    {"ticker": "SU.PA", "name": "Schneider Electric", "type": "action", "market": "euronext_paris", "country": "FR", "sector": "Industrie", "index_membership": ["CAC40", "SBF120"], "currency": "EUR"},
    {"ticker": "GLE.PA", "name": "Société Générale", "type": "action", "market": "euronext_paris", "country": "FR", "sector": "Banque", "index_membership": ["CAC40", "SBF120"], "currency": "EUR"},
    {"ticker": "STLAP.PA", "name": "Stellantis", "type": "action", "market": "euronext_paris", "country": "FR", "sector": "Automobile", "index_membership": ["CAC40", "SBF120"], "currency": "EUR"},
    {"ticker": "STMPA.PA", "name": "STMicroelectronics", "type": "action", "market": "euronext_paris", "country": "FR", "sector": "Semi-conducteurs", "index_membership": ["CAC40", "SBF120"], "currency": "EUR"},
    {"ticker": "TEP.PA", "name": "Teleperformance", "type": "action", "market": "euronext_paris", "country": "FR", "sector": "Services", "index_membership": ["CAC40", "SBF120"], "currency": "EUR"},
    {"ticker": "HO.PA", "name": "Thales", "type": "action", "market": "euronext_paris", "country": "FR", "sector": "Défense", "index_membership": ["CAC40", "SBF120"], "currency": "EUR"},
    {"ticker": "TTE.PA", "name": "TotalEnergies", "type": "action", "market": "euronext_paris", "country": "FR", "sector": "Énergie", "index_membership": ["CAC40", "SBF120"], "currency": "EUR"},
    {"ticker": "URW.PA", "name": "Unibail-Rodamco", "type": "action", "market": "euronext_paris", "country": "FR", "sector": "Immobilier", "index_membership": ["CAC40", "SBF120"], "currency": "EUR"},
    {"ticker": "VIE.PA", "name": "Veolia", "type": "action", "market": "euronext_paris", "country": "FR", "sector": "Environnement", "index_membership": ["CAC40", "SBF120"], "currency": "EUR"},
    {"ticker": "DG.PA", "name": "Vinci", "type": "action", "market": "euronext_paris", "country": "FR", "sector": "Construction", "index_membership": ["CAC40", "SBF120"], "currency": "EUR"},
    {"ticker": "VIV.PA", "name": "Vivendi", "type": "action", "market": "euronext_paris", "country": "FR", "sector": "Médias", "index_membership": ["CAC40", "SBF120"], "currency": "EUR"},
    {"ticker": "WLN.PA", "name": "Worldline", "type": "action", "market": "euronext_paris", "country": "FR", "sector": "Paiements", "index_membership": ["CAC40", "SBF120"], "currency": "EUR"},
    # SBF 120 additionnels (France)
    {"ticker": "AF.PA", "name": "Air France-KLM", "type": "action", "market": "euronext_paris", "country": "FR", "sector": "Transport", "index_membership": ["SBF120"], "currency": "EUR"},
    {"ticker": "AKE.PA", "name": "Arkema", "type": "action", "market": "euronext_paris", "country": "FR", "sector": "Chimie", "index_membership": ["SBF120"], "currency": "EUR"},
    {"ticker": "ATO.PA", "name": "Atos", "type": "action", "market": "euronext_paris", "country": "FR", "sector": "Technologie", "index_membership": ["SBF120"], "currency": "EUR"},
    {"ticker": "BB.PA", "name": "Bic", "type": "action", "market": "euronext_paris", "country": "FR", "sector": "Consommation", "index_membership": ["SBF120"], "currency": "EUR"},
    {"ticker": "BIM.PA", "name": "BioMérieux", "type": "action", "market": "euronext_paris", "country": "FR", "sector": "Santé", "index_membership": ["SBF120"], "currency": "EUR"},
    {"ticker": "BOL.PA", "name": "Bolloré", "type": "action", "market": "euronext_paris", "country": "FR", "sector": "Transport", "index_membership": ["SBF120"], "currency": "EUR"},
    {"ticker": "CGG.PA", "name": "CGG", "type": "action", "market": "euronext_paris", "country": "FR", "sector": "Énergie", "index_membership": ["SBF120"], "currency": "EUR"},
    {"ticker": "CO.PA", "name": "Casino", "type": "action", "market": "euronext_paris", "country": "FR", "sector": "Distribution", "index_membership": ["SBF120"], "currency": "EUR"},
    {"ticker": "COV.PA", "name": "Covivio", "type": "action", "market": "euronext_paris", "country": "FR", "sector": "Immobilier", "index_membership": ["SBF120"], "currency": "EUR"},
    {"ticker": "AM.PA", "name": "Dassault Aviation", "type": "action", "market": "euronext_paris", "country": "FR", "sector": "Aérospatial", "index_membership": ["SBF120"], "currency": "EUR"},
    {"ticker": "DBG.PA", "name": "Derichebourg", "type": "action", "market": "euronext_paris", "country": "FR", "sector": "Environnement", "index_membership": ["SBF120"], "currency": "EUR"},
    {"ticker": "EDEN.PA", "name": "Edenred", "type": "action", "market": "euronext_paris", "country": "FR", "sector": "Services", "index_membership": ["SBF120"], "currency": "EUR"},
    {"ticker": "FGR.PA", "name": "Eiffage", "type": "action", "market": "euronext_paris", "country": "FR", "sector": "Construction", "index_membership": ["SBF120"], "currency": "EUR"},
    {"ticker": "ELIOR.PA", "name": "Elior Group", "type": "action", "market": "euronext_paris", "country": "FR", "sector": "Restauration", "index_membership": ["SBF120"], "currency": "EUR"},
    {"ticker": "RF.PA", "name": "Eurazeo", "type": "action", "market": "euronext_paris", "country": "FR", "sector": "Finance", "index_membership": ["SBF120"], "currency": "EUR"},
    {"ticker": "ETL.PA", "name": "Eutelsat", "type": "action", "market": "euronext_paris", "country": "FR", "sector": "Télécoms", "index_membership": ["SBF120"], "currency": "EUR"},
    {"ticker": "FDJ.PA", "name": "FDJ", "type": "action", "market": "euronext_paris", "country": "FR", "sector": "Jeux", "index_membership": ["SBF120"], "currency": "EUR"},
    {"ticker": "FNAC.PA", "name": "Fnac Darty", "type": "action", "market": "euronext_paris", "country": "FR", "sector": "Distribution", "index_membership": ["SBF120"], "currency": "EUR"},
    {"ticker": "GET.PA", "name": "Getlink", "type": "action", "market": "euronext_paris", "country": "FR", "sector": "Transport", "index_membership": ["SBF120"], "currency": "EUR"},
    {"ticker": "GTT.PA", "name": "GTT", "type": "action", "market": "euronext_paris", "country": "FR", "sector": "Énergie", "index_membership": ["SBF120"], "currency": "EUR"},
    {"ticker": "ILD.PA", "name": "Iliad", "type": "action", "market": "euronext_paris", "country": "FR", "sector": "Télécoms", "index_membership": ["SBF120"], "currency": "EUR"},
    {"ticker": "IPS.PA", "name": "Ipsen", "type": "action", "market": "euronext_paris", "country": "FR", "sector": "Pharmacie", "index_membership": ["SBF120"], "currency": "EUR"},
    {"ticker": "IPN.PA", "name": "Ipsos", "type": "action", "market": "euronext_paris", "country": "FR", "sector": "Études", "index_membership": ["SBF120"], "currency": "EUR"},
    {"ticker": "NK.PA", "name": "Imerys", "type": "action", "market": "euronext_paris", "country": "FR", "sector": "Matériaux", "index_membership": ["SBF120"], "currency": "EUR"},
    {"ticker": "KOF.PA", "name": "Korian", "type": "action", "market": "euronext_paris", "country": "FR", "sector": "Santé", "index_membership": ["SBF120"], "currency": "EUR"},
    {"ticker": "LI.PA", "name": "Klepierre", "type": "action", "market": "euronext_paris", "country": "FR", "sector": "Immobilier", "index_membership": ["SBF120"], "currency": "EUR"},
    {"ticker": "MMB.PA", "name": "Lagardère", "type": "action", "market": "euronext_paris", "country": "FR", "sector": "Médias", "index_membership": ["SBF120"], "currency": "EUR"},
    {"ticker": "MAU.PA", "name": "Maurel & Prom", "type": "action", "market": "euronext_paris", "country": "FR", "sector": "Énergie", "index_membership": ["SBF120"], "currency": "EUR"},
    {"ticker": "MRN.PA", "name": "Mersen", "type": "action", "market": "euronext_paris", "country": "FR", "sector": "Industrie", "index_membership": ["SBF120"], "currency": "EUR"},
    {"ticker": "NEX.PA", "name": "Nexans", "type": "action", "market": "euronext_paris", "country": "FR", "sector": "Industrie", "index_membership": ["SBF120"], "currency": "EUR"},
    {"ticker": "NXI.PA", "name": "Nexity", "type": "action", "market": "euronext_paris", "country": "FR", "sector": "Immobilier", "index_membership": ["SBF120"], "currency": "EUR"},
    {"ticker": "PARRO.PA", "name": "Parrot", "type": "action", "market": "euronext_paris", "country": "FR", "sector": "Technologie", "index_membership": ["SBF120"], "currency": "EUR"},
    {"ticker": "PAT.PA", "name": "Plastic Omnium", "type": "action", "market": "euronext_paris", "country": "FR", "sector": "Automobile", "index_membership": ["SBF120"], "currency": "EUR"},
    {"ticker": "RCO.PA", "name": "Rémy Cointreau", "type": "action", "market": "euronext_paris", "country": "FR", "sector": "Boissons", "index_membership": ["SBF120"], "currency": "EUR"},
    {"ticker": "RXL.PA", "name": "Rexel", "type": "action", "market": "euronext_paris", "country": "FR", "sector": "Distribution", "index_membership": ["SBF120"], "currency": "EUR"},
    {"ticker": "RUI.PA", "name": "Rubis", "type": "action", "market": "euronext_paris", "country": "FR", "sector": "Énergie", "index_membership": ["SBF120"], "currency": "EUR"},
    {"ticker": "SRP.PA", "name": "Sartorius Stedim", "type": "action", "market": "euronext_paris", "country": "FR", "sector": "Santé", "index_membership": ["SBF120"], "currency": "EUR"},
    {"ticker": "SK.PA", "name": "SEB", "type": "action", "market": "euronext_paris", "country": "FR", "sector": "Consommation", "index_membership": ["SBF120"], "currency": "EUR"},
    {"ticker": "SOI.PA", "name": "Soitec", "type": "action", "market": "euronext_paris", "country": "FR", "sector": "Semi-conducteurs", "index_membership": ["SBF120"], "currency": "EUR"},
    {"ticker": "LTA.PA", "name": "Sopra Steria", "type": "action", "market": "euronext_paris", "country": "FR", "sector": "Technologie", "index_membership": ["SBF120"], "currency": "EUR"},
    {"ticker": "SPIE.PA", "name": "Spie", "type": "action", "market": "euronext_paris", "country": "FR", "sector": "Services", "index_membership": ["SBF120"], "currency": "EUR"},
    {"ticker": "TFI.PA", "name": "TF1", "type": "action", "market": "euronext_paris", "country": "FR", "sector": "Médias", "index_membership": ["SBF120"], "currency": "EUR"},
    {"ticker": "TKO.PA", "name": "Technip Energies", "type": "action", "market": "euronext_paris", "country": "FR", "sector": "Énergie", "index_membership": ["SBF120"], "currency": "EUR"},
    {"ticker": "UBI.PA", "name": "Ubisoft", "type": "action", "market": "euronext_paris", "country": "FR", "sector": "Jeux vidéo", "index_membership": ["SBF120"], "currency": "EUR"},
    {"ticker": "FR.PA", "name": "Valéo", "type": "action", "market": "euronext_paris", "country": "FR", "sector": "Automobile", "index_membership": ["SBF120"], "currency": "EUR"},
    {"ticker": "VLA.PA", "name": "Vallourec", "type": "action", "market": "euronext_paris", "country": "FR", "sector": "Industrie", "index_membership": ["SBF120"], "currency": "EUR"},
    {"ticker": "VCT.PA", "name": "Vicat", "type": "action", "market": "euronext_paris", "country": "FR", "sector": "Matériaux", "index_membership": ["SBF120"], "currency": "EUR"},
    {"ticker": "VRLA.PA", "name": "Verallia", "type": "action", "market": "euronext_paris", "country": "FR", "sector": "Emballage", "index_membership": ["SBF120"], "currency": "EUR"},
    {"ticker": "SW.PA", "name": "Sodexo", "type": "action", "market": "euronext_paris", "country": "FR", "sector": "Restauration", "index_membership": ["SBF120"], "currency": "EUR"},
    # DAX (Germany)
    {"ticker": "ADS.DE", "name": "Adidas", "type": "action", "market": "xetra", "country": "DE", "sector": "Sport", "index_membership": ["DAX"], "currency": "EUR"},
    {"ticker": "ALV.DE", "name": "Allianz", "type": "action", "market": "xetra", "country": "DE", "sector": "Assurance", "index_membership": ["DAX"], "currency": "EUR"},
    {"ticker": "BAS.DE", "name": "BASF", "type": "action", "market": "xetra", "country": "DE", "sector": "Chimie", "index_membership": ["DAX"], "currency": "EUR"},
    {"ticker": "BAYN.DE", "name": "Bayer", "type": "action", "market": "xetra", "country": "DE", "sector": "Pharmacie", "index_membership": ["DAX"], "currency": "EUR"},
    {"ticker": "BMW.DE", "name": "BMW", "type": "action", "market": "xetra", "country": "DE", "sector": "Automobile", "index_membership": ["DAX"], "currency": "EUR"},
    {"ticker": "BEI.DE", "name": "Beiersdorf", "type": "action", "market": "xetra", "country": "DE", "sector": "Cosmétiques", "index_membership": ["DAX"], "currency": "EUR"},
    {"ticker": "CON.DE", "name": "Continental", "type": "action", "market": "xetra", "country": "DE", "sector": "Automobile", "index_membership": ["DAX"], "currency": "EUR"},
    {"ticker": "1COV.DE", "name": "Covestro", "type": "action", "market": "xetra", "country": "DE", "sector": "Chimie", "index_membership": ["DAX"], "currency": "EUR"},
    {"ticker": "DTG.DE", "name": "Daimler Truck", "type": "action", "market": "xetra", "country": "DE", "sector": "Automobile", "index_membership": ["DAX"], "currency": "EUR"},
    {"ticker": "DBK.DE", "name": "Deutsche Bank", "type": "action", "market": "xetra", "country": "DE", "sector": "Banque", "index_membership": ["DAX"], "currency": "EUR"},
    {"ticker": "DB1.DE", "name": "Deutsche Börse", "type": "action", "market": "xetra", "country": "DE", "sector": "Finance", "index_membership": ["DAX"], "currency": "EUR"},
    {"ticker": "DPW.DE", "name": "Deutsche Post", "type": "action", "market": "xetra", "country": "DE", "sector": "Logistique", "index_membership": ["DAX"], "currency": "EUR"},
    {"ticker": "DTE.DE", "name": "Deutsche Telekom", "type": "action", "market": "xetra", "country": "DE", "sector": "Télécoms", "index_membership": ["DAX"], "currency": "EUR"},
    {"ticker": "EOAN.DE", "name": "E.ON", "type": "action", "market": "xetra", "country": "DE", "sector": "Énergie", "index_membership": ["DAX"], "currency": "EUR"},
    {"ticker": "FRE.DE", "name": "Fresenius", "type": "action", "market": "xetra", "country": "DE", "sector": "Santé", "index_membership": ["DAX"], "currency": "EUR"},
    {"ticker": "FME.DE", "name": "Fresenius Medical", "type": "action", "market": "xetra", "country": "DE", "sector": "Santé", "index_membership": ["DAX"], "currency": "EUR"},
    {"ticker": "HEI.DE", "name": "HeidelbergCement", "type": "action", "market": "xetra", "country": "DE", "sector": "Matériaux", "index_membership": ["DAX"], "currency": "EUR"},
    {"ticker": "HEN3.DE", "name": "Henkel", "type": "action", "market": "xetra", "country": "DE", "sector": "Consommation", "index_membership": ["DAX"], "currency": "EUR"},
    {"ticker": "IFX.DE", "name": "Infineon", "type": "action", "market": "xetra", "country": "DE", "sector": "Semi-conducteurs", "index_membership": ["DAX"], "currency": "EUR"},
    {"ticker": "LIN.DE", "name": "Linde", "type": "action", "market": "xetra", "country": "DE", "sector": "Chimie", "index_membership": ["DAX"], "currency": "EUR"},
    {"ticker": "MBG.DE", "name": "Mercedes-Benz", "type": "action", "market": "xetra", "country": "DE", "sector": "Automobile", "index_membership": ["DAX"], "currency": "EUR"},
    {"ticker": "MRK.DE", "name": "Merck KGaA", "type": "action", "market": "xetra", "country": "DE", "sector": "Pharmacie", "index_membership": ["DAX"], "currency": "EUR"},
    {"ticker": "MTX.DE", "name": "MTU Aero Engines", "type": "action", "market": "xetra", "country": "DE", "sector": "Aérospatial", "index_membership": ["DAX"], "currency": "EUR"},
    {"ticker": "MUV2.DE", "name": "Munich Re", "type": "action", "market": "xetra", "country": "DE", "sector": "Assurance", "index_membership": ["DAX"], "currency": "EUR"},
    {"ticker": "P911.DE", "name": "Porsche", "type": "action", "market": "xetra", "country": "DE", "sector": "Automobile", "index_membership": ["DAX"], "currency": "EUR"},
    {"ticker": "PAH3.DE", "name": "Porsche Automobil", "type": "action", "market": "xetra", "country": "DE", "sector": "Automobile", "index_membership": ["DAX"], "currency": "EUR"},
    {"ticker": "QIA.DE", "name": "Qiagen", "type": "action", "market": "xetra", "country": "DE", "sector": "Santé", "index_membership": ["DAX"], "currency": "EUR"},
    {"ticker": "RWE.DE", "name": "RWE", "type": "action", "market": "xetra", "country": "DE", "sector": "Énergie", "index_membership": ["DAX"], "currency": "EUR"},
    {"ticker": "SAP.DE", "name": "SAP", "type": "action", "market": "xetra", "country": "DE", "sector": "Technologie", "index_membership": ["DAX"], "currency": "EUR"},
    {"ticker": "SIE.DE", "name": "Siemens", "type": "action", "market": "xetra", "country": "DE", "sector": "Industrie", "index_membership": ["DAX"], "currency": "EUR"},
    {"ticker": "ENR.DE", "name": "Siemens Energy", "type": "action", "market": "xetra", "country": "DE", "sector": "Énergie", "index_membership": ["DAX"], "currency": "EUR"},
    {"ticker": "SHL.DE", "name": "Siemens Healthineers", "type": "action", "market": "xetra", "country": "DE", "sector": "Santé", "index_membership": ["DAX"], "currency": "EUR"},
    {"ticker": "SY1.DE", "name": "Symrise", "type": "action", "market": "xetra", "country": "DE", "sector": "Chimie", "index_membership": ["DAX"], "currency": "EUR"},
    {"ticker": "VOW3.DE", "name": "Volkswagen", "type": "action", "market": "xetra", "country": "DE", "sector": "Automobile", "index_membership": ["DAX"], "currency": "EUR"},
    {"ticker": "VNA.DE", "name": "Vonovia", "type": "action", "market": "xetra", "country": "DE", "sector": "Immobilier", "index_membership": ["DAX"], "currency": "EUR"},
    {"ticker": "ZAL.DE", "name": "Zalando", "type": "action", "market": "xetra", "country": "DE", "sector": "E-commerce", "index_membership": ["DAX"], "currency": "EUR"},
    # AEX (Netherlands)
    {"ticker": "ADYEN.AS", "name": "Adyen", "type": "action", "market": "euronext_amsterdam", "country": "NL", "sector": "Paiements", "index_membership": ["AEX"], "currency": "EUR"},
    {"ticker": "AGN.AS", "name": "Aegon", "type": "action", "market": "euronext_amsterdam", "country": "NL", "sector": "Assurance", "index_membership": ["AEX"], "currency": "EUR"},
    {"ticker": "AD.AS", "name": "Ahold Delhaize", "type": "action", "market": "euronext_amsterdam", "country": "NL", "sector": "Distribution", "index_membership": ["AEX"], "currency": "EUR"},
    {"ticker": "AKZA.AS", "name": "Akzo Nobel", "type": "action", "market": "euronext_amsterdam", "country": "NL", "sector": "Chimie", "index_membership": ["AEX"], "currency": "EUR"},
    {"ticker": "ASML.AS", "name": "ASML", "type": "action", "market": "euronext_amsterdam", "country": "NL", "sector": "Semi-conducteurs", "index_membership": ["AEX"], "currency": "EUR"},
    {"ticker": "ASR.AS", "name": "ASR Nederland", "type": "action", "market": "euronext_amsterdam", "country": "NL", "sector": "Assurance", "index_membership": ["AEX"], "currency": "EUR"},
    {"ticker": "HEIA.AS", "name": "Heineken", "type": "action", "market": "euronext_amsterdam", "country": "NL", "sector": "Boissons", "index_membership": ["AEX"], "currency": "EUR"},
    {"ticker": "IMCD.AS", "name": "IMCD", "type": "action", "market": "euronext_amsterdam", "country": "NL", "sector": "Chimie", "index_membership": ["AEX"], "currency": "EUR"},
    {"ticker": "INGA.AS", "name": "ING Group", "type": "action", "market": "euronext_amsterdam", "country": "NL", "sector": "Banque", "index_membership": ["AEX"], "currency": "EUR"},
    {"ticker": "KPN.AS", "name": "KPN", "type": "action", "market": "euronext_amsterdam", "country": "NL", "sector": "Télécoms", "index_membership": ["AEX"], "currency": "EUR"},
    {"ticker": "NN.AS", "name": "NN Group", "type": "action", "market": "euronext_amsterdam", "country": "NL", "sector": "Assurance", "index_membership": ["AEX"], "currency": "EUR"},
    {"ticker": "PHIA.AS", "name": "Philips", "type": "action", "market": "euronext_amsterdam", "country": "NL", "sector": "Santé", "index_membership": ["AEX"], "currency": "EUR"},
    {"ticker": "PRX.AS", "name": "Prosus", "type": "action", "market": "euronext_amsterdam", "country": "NL", "sector": "Technologie", "index_membership": ["AEX"], "currency": "EUR"},
    {"ticker": "RAND.AS", "name": "Randstad", "type": "action", "market": "euronext_amsterdam", "country": "NL", "sector": "RH", "index_membership": ["AEX"], "currency": "EUR"},
    {"ticker": "REN.AS", "name": "RELX", "type": "action", "market": "euronext_amsterdam", "country": "NL", "sector": "Édition", "index_membership": ["AEX"], "currency": "EUR"},
    {"ticker": "SHELL.AS", "name": "Shell", "type": "action", "market": "euronext_amsterdam", "country": "NL", "sector": "Énergie", "index_membership": ["AEX"], "currency": "EUR"},
    {"ticker": "UNA.AS", "name": "Unilever", "type": "action", "market": "euronext_amsterdam", "country": "NL", "sector": "Consommation", "index_membership": ["AEX"], "currency": "EUR"},
    {"ticker": "WKL.AS", "name": "Wolters Kluwer", "type": "action", "market": "euronext_amsterdam", "country": "NL", "sector": "Édition", "index_membership": ["AEX"], "currency": "EUR"},
    # BEL 20 (Belgium)
    {"ticker": "ABI.BR", "name": "AB InBev", "type": "action", "market": "euronext_brussels", "country": "BE", "sector": "Boissons", "index_membership": ["BEL20"], "currency": "EUR"},
    {"ticker": "ACKB.BR", "name": "Ackermans & van Haaren", "type": "action", "market": "euronext_brussels", "country": "BE", "sector": "Holdings", "index_membership": ["BEL20"], "currency": "EUR"},
    {"ticker": "AGS.BR", "name": "Ageas", "type": "action", "market": "euronext_brussels", "country": "BE", "sector": "Assurance", "index_membership": ["BEL20"], "currency": "EUR"},
    {"ticker": "APAM.BR", "name": "Aperam", "type": "action", "market": "euronext_brussels", "country": "BE", "sector": "Métallurgie", "index_membership": ["BEL20"], "currency": "EUR"},
    {"ticker": "ARGX.BR", "name": "Argenx", "type": "action", "market": "euronext_brussels", "country": "BE", "sector": "Biotechnologie", "index_membership": ["BEL20"], "currency": "EUR"},
    {"ticker": "KBC.BR", "name": "KBC Group", "type": "action", "market": "euronext_brussels", "country": "BE", "sector": "Banque", "index_membership": ["BEL20"], "currency": "EUR"},
    {"ticker": "SOLB.BR", "name": "Solvay", "type": "action", "market": "euronext_brussels", "country": "BE", "sector": "Chimie", "index_membership": ["BEL20"], "currency": "EUR"},
    {"ticker": "UCB.BR", "name": "UCB", "type": "action", "market": "euronext_brussels", "country": "BE", "sector": "Pharmacie", "index_membership": ["BEL20"], "currency": "EUR"},
    {"ticker": "UMI.BR", "name": "Umicore", "type": "action", "market": "euronext_brussels", "country": "BE", "sector": "Matériaux", "index_membership": ["BEL20"], "currency": "EUR"},
    # ETFs européens populaires
    {"ticker": "CAC.PA", "name": "Lyxor CAC 40 ETF", "type": "etf", "market": "euronext_paris", "country": "FR", "sector": "Indice", "index_membership": [], "currency": "EUR"},
    {"ticker": "CW8.PA", "name": "Amundi MSCI World ETF", "type": "etf", "market": "euronext_paris", "country": "FR", "sector": "Indice", "index_membership": [], "currency": "EUR"},
    {"ticker": "ESE.PA", "name": "BNP Easy S&P 500 ETF", "type": "etf", "market": "euronext_paris", "country": "FR", "sector": "Indice", "index_membership": [], "currency": "EUR"},
    {"ticker": "PAEEM.PA", "name": "Amundi ETF MSCI EM", "type": "etf", "market": "euronext_paris", "country": "FR", "sector": "Émergents", "index_membership": [], "currency": "EUR"},
    {"ticker": "PANX.PA", "name": "Amundi Nasdaq-100 ETF", "type": "etf", "market": "euronext_paris", "country": "FR", "sector": "Indice", "index_membership": [], "currency": "EUR"},
    {"ticker": "TNO.PA", "name": "Lyxor Euro Stoxx 50 ETF", "type": "etf", "market": "euronext_paris", "country": "FR", "sector": "Indice", "index_membership": [], "currency": "EUR"},
    {"ticker": "EWLD.PA", "name": "Lyxor MSCI World ETF", "type": "etf", "market": "euronext_paris", "country": "FR", "sector": "Indice", "index_membership": [], "currency": "EUR"},
    {"ticker": "LQQ.PA", "name": "Lyxor Nasdaq-100 x2 ETF", "type": "etf", "market": "euronext_paris", "country": "FR", "sector": "Levier", "index_membership": [], "currency": "EUR"},
    {"ticker": "CL2.PA", "name": "Amundi ETF Lev CAC 40", "type": "etf", "market": "euronext_paris", "country": "FR", "sector": "Levier", "index_membership": [], "currency": "EUR"},
    {"ticker": "BX4.PA", "name": "Lyxor CAC 40 Bear x2 ETF", "type": "etf", "market": "euronext_paris", "country": "FR", "sector": "Short", "index_membership": [], "currency": "EUR"},
]

MARKET_LABELS = {
    "euronext_paris": "Euronext Paris",
    "euronext_amsterdam": "Euronext Amsterdam",
    "euronext_brussels": "Euronext Bruxelles",
    "xetra": "XETRA (Francfort)",
    "lse": "London Stock Exchange",
    "borsa_italiana": "Borsa Italiana"
}

COUNTRY_LABELS = {
    "FR": "France",
    "DE": "Allemagne",
    "NL": "Pays-Bas",
    "BE": "Belgique",
    "IT": "Italie",
    "ES": "Espagne",
    "GB": "Royaume-Uni"
}

# ============ PRICE CACHE ============

price_update_status = {"running": False, "progress": 0, "total": 0, "last_error": None}

async def update_price_cache():
    """Background task: fetch prices from yfinance and cache in MongoDB"""
    import yfinance as yf

    if price_update_status["running"]:
        return
    
    price_update_status["running"] = True
    price_update_status["progress"] = 0
    price_update_status["last_error"] = None

    try:
        assets = await db.regulated_assets.find(
            {"is_active": True}, {"_id": 0, "ticker": 1}
        ).to_list(length=None)
        tickers = [a["ticker"] for a in assets]
        price_update_status["total"] = len(tickers)

        days_back_map = {"1d": 1, "5d": 5, "1mo": 21, "3mo": 63, "6mo": 126, "1y": 252}
        batch_size = 50

        for i in range(0, len(tickers), batch_size):
            batch = tickers[i:i + batch_size]
            try:
                data = yf.download(batch, period="2y", progress=False, threads=True)
                if data.empty:
                    price_update_status["progress"] = i + len(batch)
                    await asyncio.sleep(3)
                    continue

                for ticker in batch:
                    try:
                        if len(batch) == 1:
                            closes = data["Close"]
                        else:
                            if ticker not in data["Close"].columns:
                                continue
                            closes = data["Close"][ticker]

                        closes = closes.dropna()
                        if len(closes) == 0:
                            continue

                        current = float(closes.iloc[-1])
                        update_fields = {
                            "cached_price": round(current, 2),
                            "price_updated_at": datetime.now(timezone.utc).isoformat()
                        }

                        for period_key, days in days_back_map.items():
                            idx = min(days, len(closes) - 1)
                            if idx > 0:
                                compare = float(closes.iloc[-idx - 1])
                                if compare and not pd.isna(compare) and compare != 0:
                                    change = ((current - compare) / compare) * 100
                                    update_fields[f"cached_change_{period_key}"] = round(change, 2)

                        await db.regulated_assets.update_one(
                            {"ticker": ticker},
                            {"$set": update_fields}
                        )
                    except Exception as e:
                        logger.debug(f"Price cache error for {ticker}: {e}")

            except Exception as e:
                logger.warning(f"Batch price fetch error: {e}")

            price_update_status["progress"] = i + len(batch)
            await asyncio.sleep(2)  # Rate limit delay

        logger.info(f"Price cache updated for {len(tickers)} assets")
    except Exception as e:
        logger.error(f"Price cache update failed: {e}")
        price_update_status["last_error"] = str(e)
    finally:
        price_update_status["running"] = False

@assets_router.post("/update-prices")
async def trigger_price_update(user: dict = Depends(get_current_user)):
    """Trigger background price cache update (Admin only)"""
    if price_update_status["running"]:
        return {"message": "Mise à jour déjà en cours", "status": price_update_status}
    asyncio.create_task(update_price_cache())
    return {"message": "Mise à jour des prix lancée en arrière-plan", "status": price_update_status}

@assets_router.get("/price-status")
async def get_price_status(user: dict = Depends(get_current_user)):
    """Get the status of the price cache update"""
    cached_count = await db.regulated_assets.count_documents({"cached_price": {"$exists": True, "$ne": None}})
    total_count = await db.regulated_assets.count_documents({"is_active": True})
    
    sample = await db.regulated_assets.find_one(
        {"price_updated_at": {"$exists": True}},
        {"_id": 0, "price_updated_at": 1}
    )
    
    return {
        "update_running": price_update_status["running"],
        "progress": price_update_status["progress"],
        "total": price_update_status["total"],
        "cached_count": cached_count,
        "total_count": total_count,
        "last_updated": sample.get("price_updated_at") if sample else None,
        "last_error": price_update_status["last_error"]
    }

@assets_router.get("/seed")
async def seed_assets(user: dict = Depends(get_current_user)):
    """Seed the database with European regulated assets (Admin only)"""
    if user.get("role") != "admin":
        raise HTTPException(status_code=403, detail="Admin access required")
    
    inserted = 0
    updated = 0
    
    for asset_data in EUROPEAN_ASSETS_SEED:
        existing = await db.regulated_assets.find_one({"ticker": asset_data["ticker"]})
        
        if existing:
            await db.regulated_assets.update_one(
                {"ticker": asset_data["ticker"]},
                {"$set": {**asset_data, "updated_at": datetime.now(timezone.utc).isoformat()}}
            )
            updated += 1
        else:
            asset_data["id"] = f"asset_{uuid.uuid4().hex[:12]}"
            asset_data["is_active"] = True
            asset_data["created_at"] = datetime.now(timezone.utc).isoformat()
            asset_data["updated_at"] = datetime.now(timezone.utc).isoformat()
            await db.regulated_assets.insert_one(asset_data)
            inserted += 1
    
    return {"message": f"Seed complete: {inserted} inserted, {updated} updated", "total": len(EUROPEAN_ASSETS_SEED)}

@assets_router.get("/scrape")
async def scrape_assets(user: dict = Depends(get_current_user)):
    """Scrape European stocks from web sources (Admin only) - This may take several minutes"""
    if user.get("role") != "admin":
        raise HTTPException(status_code=403, detail="Admin access required")
    
    from scraper import scrape_all_european_stocks
    
    try:
        # Run scraping
        logger.info("Starting web scraping for European stocks...")
        stocks = scrape_all_european_stocks()
        
        inserted = 0
        updated = 0
        
        for stock_data in stocks:
            existing = await db.regulated_assets.find_one({"ticker": stock_data["ticker"]})
            
            if existing:
                await db.regulated_assets.update_one(
                    {"ticker": stock_data["ticker"]},
                    {"$set": {**stock_data, "updated_at": datetime.now(timezone.utc).isoformat()}}
                )
                updated += 1
            else:
                stock_data["id"] = f"asset_{uuid.uuid4().hex[:12]}"
                stock_data["is_active"] = True
                stock_data["created_at"] = datetime.now(timezone.utc).isoformat()
                stock_data["updated_at"] = datetime.now(timezone.utc).isoformat()
                await db.regulated_assets.insert_one(stock_data)
                inserted += 1
        
        # Count by country
        by_country = {}
        for s in stocks:
            c = s['country']
            by_country[c] = by_country.get(c, 0) + 1
        
        return {
            "message": f"Scraping complete: {inserted} inserted, {updated} updated",
            "total_scraped": len(stocks),
            "by_country": by_country
        }
    
    except Exception as e:
        logger.error(f"Scraping error: {e}")
        raise HTTPException(status_code=500, detail=f"Scraping failed: {str(e)}")

@assets_router.get("/scrape-etfs")
async def scrape_etfs(user: dict = Depends(get_current_user)):
    """Scrape European ETFs via yfinance (Admin only) - This may take several minutes"""
    if user.get("role") != "admin":
        raise HTTPException(status_code=403, detail="Admin access required")
    
    from scraper import scrape_etfs_via_yfinance
    
    try:
        logger.info("Starting ETF scraping via yfinance...")
        etfs = scrape_etfs_via_yfinance()
        
        inserted = 0
        updated = 0
        
        for etf_data in etfs:
            existing = await db.regulated_assets.find_one({"ticker": etf_data["ticker"]})
            
            if existing:
                await db.regulated_assets.update_one(
                    {"ticker": etf_data["ticker"]},
                    {"$set": {**etf_data, "updated_at": datetime.now(timezone.utc).isoformat()}}
                )
                updated += 1
            else:
                etf_data["id"] = f"asset_{uuid.uuid4().hex[:12]}"
                etf_data["is_active"] = True
                etf_data["created_at"] = datetime.now(timezone.utc).isoformat()
                etf_data["updated_at"] = datetime.now(timezone.utc).isoformat()
                await db.regulated_assets.insert_one(etf_data)
                inserted += 1
        
        # Count by country
        by_country = {}
        for e in etfs:
            c = e['country']
            by_country[c] = by_country.get(c, 0) + 1
        
        return {
            "message": f"ETF scraping complete: {inserted} inserted, {updated} updated",
            "total_scraped": len(etfs),
            "by_country": by_country
        }
    
    except Exception as e:
        logger.error(f"ETF scraping error: {e}")
        raise HTTPException(status_code=500, detail=f"ETF scraping failed: {str(e)}")

@assets_router.get("/scrape-us")
async def scrape_us_assets_endpoint(user: dict = Depends(get_current_user)):
    """Scrape US stocks and ETFs (Admin only)"""
    if user.get("role") != "admin":
        raise HTTPException(status_code=403, detail="Admin access required")
    from scraper import scrape_all_us_assets
    try:
        logger.info("Starting US assets scraping...")
        assets = scrape_all_us_assets()
        inserted = 0
        updated = 0
        for asset_data in assets:
            existing = await db.regulated_assets.find_one({"ticker": asset_data["ticker"]})
            if existing:
                await db.regulated_assets.update_one(
                    {"ticker": asset_data["ticker"]},
                    {"$set": {**asset_data, "updated_at": datetime.now(timezone.utc).isoformat()}}
                )
                updated += 1
            else:
                asset_data["id"] = f"asset_{uuid.uuid4().hex[:12]}"
                asset_data["created_at"] = datetime.now(timezone.utc).isoformat()
                asset_data["updated_at"] = datetime.now(timezone.utc).isoformat()
                await db.regulated_assets.insert_one(asset_data)
                inserted += 1
        stocks_count = sum(1 for a in assets if a["type"] == "Stock")
        etfs_count = sum(1 for a in assets if a["type"] == "ETF")
        return {
            "message": f"US scraping complete: {inserted} inserted, {updated} updated",
            "total_scraped": len(assets),
            "stocks": stocks_count,
            "etfs": etfs_count
        }
    except Exception as e:
        logger.error(f"US scraping error: {e}")
        raise HTTPException(status_code=500, detail=f"US scraping failed: {str(e)}")

@assets_router.get("/list")
async def list_assets(
    search: Optional[str] = None,
    type: Optional[str] = None,
    market: Optional[str] = None,
    country: Optional[str] = None,
    sector: Optional[str] = None,
    index: Optional[str] = None,
    page: int = 1,
    per_page: int = 30,
    variation_period: str = "1d",  # 1d, 5d, 1mo, 3mo, 6mo, 1y
    sort_by: str = "ticker",  # ticker, name, type, country, sector, price, change
    sort_order: str = "asc",  # asc, desc
    user: dict = Depends(get_current_user)
):
    """List all regulated assets with filters, cached prices, and sorting"""
    query = {"is_active": True}
    page = max(1, page)
    per_page = min(max(1, per_page), 200)

    if search:
        safe_search = re.escape(search.strip())
        query["$or"] = [
            {"ticker": {"$regex": safe_search, "$options": "i"}},
            {"name": {"$regex": safe_search, "$options": "i"}}
        ]
    
    if type:
        query["type"] = type
    
    if market:
        query["market"] = market
    
    if country:
        query["country"] = country
    
    if sector:
        query["sector"] = {"$regex": re.escape(sector), "$options": "i"}
    
    if index:
        query["index_membership"] = index
    
    total = await db.regulated_assets.count_documents(query)
    
    # Map sort_by to actual MongoDB field
    change_field_map = {
        "1d": "cached_change_1d",
        "5d": "cached_change_5d",
        "1mo": "cached_change_1mo",
        "3mo": "cached_change_3mo",
        "6mo": "cached_change_6mo",
        "1y": "cached_change_1y",
    }
    
    if sort_by == "price":
        mongo_sort_field = "cached_price"
    elif sort_by == "change":
        mongo_sort_field = change_field_map.get(variation_period, "cached_change_1d")
    elif sort_by in ("ticker", "name", "type", "country", "sector", "market"):
        mongo_sort_field = sort_by
    else:
        mongo_sort_field = "ticker"
    
    sort_direction = 1 if sort_order == "asc" else -1
    skip = (page - 1) * per_page
    
    cursor = db.regulated_assets.find(query, {"_id": 0}).sort(mongo_sort_field, sort_direction).skip(skip).limit(per_page)
    assets = await cursor.to_list(length=per_page)
    
    # Map cached fields to display fields
    change_field = change_field_map.get(variation_period, "cached_change_1d")
    for asset in assets:
        asset["current_price"] = asset.get("cached_price")
        asset["change_percent"] = asset.get(change_field)
    
    # Get last price update time
    sample = await db.regulated_assets.find_one(
        {"is_active": True, "price_updated_at": {"$exists": True}},
        {"_id": 0, "price_updated_at": 1}
    )
    price_updated_at = sample.get("price_updated_at") if sample else None
    
    return {
        "assets": assets,
        "total": total,
        "page": page,
        "per_page": per_page,
        "variation_period": variation_period,
        "sort_by": sort_by,
        "sort_order": sort_order,
        "price_updated_at": price_updated_at,
        "filters": {
            "search": search,
            "type": type,
            "market": market,
            "country": country,
            "sector": sector,
            "index": index
        }
    }

@assets_router.get("/filters")
async def get_asset_filters(user: dict = Depends(get_current_user)):
    """Get available filter options"""
    types = await db.regulated_assets.distinct("type", {"is_active": True})
    markets = await db.regulated_assets.distinct("market", {"is_active": True})
    countries = await db.regulated_assets.distinct("country", {"is_active": True})
    sectors = await db.regulated_assets.distinct("sector", {"is_active": True})
    indices = await db.regulated_assets.distinct("index_membership", {"is_active": True})
    
    return {
        "types": [{"value": t, "label": t.upper()} for t in types if t],
        "markets": [{"value": m, "label": MARKET_LABELS.get(m, m)} for m in markets if m],
        "countries": [{"value": c, "label": COUNTRY_LABELS.get(c, c)} for c in countries if c],
        "sectors": sorted([s for s in sectors if s]),
        "indices": sorted([i for i in indices if i])
    }

@assets_router.get("/{asset_id}")
async def get_asset(asset_id: str, user: dict = Depends(get_current_user)):
    """Get a single asset by ID"""
    asset = await db.regulated_assets.find_one({"id": asset_id}, {"_id": 0})
    if not asset:
        raise HTTPException(status_code=404, detail="Asset not found")
    return asset

@assets_router.post("/create")
async def create_asset(asset: RegulatedAssetCreate, user: dict = Depends(get_current_user)):
    """Create a new regulated asset (Admin only)"""
    if user.get("role") != "admin":
        raise HTTPException(status_code=403, detail="Admin access required")
    
    existing = await db.regulated_assets.find_one({"ticker": asset.ticker})
    if existing:
        raise HTTPException(status_code=400, detail="Asset with this ticker already exists")
    
    asset_dict = asset.model_dump()
    asset_dict["id"] = f"asset_{uuid.uuid4().hex[:12]}"
    asset_dict["is_active"] = True
    asset_dict["created_at"] = datetime.now(timezone.utc).isoformat()
    asset_dict["updated_at"] = datetime.now(timezone.utc).isoformat()
    
    await db.regulated_assets.insert_one(asset_dict)
    
    if "_id" in asset_dict:
        del asset_dict["_id"]
    return asset_dict

@assets_router.put("/{asset_id}")
async def update_asset(asset_id: str, asset: RegulatedAssetUpdate, user: dict = Depends(get_current_user)):
    """Update an existing asset (Admin only)"""
    if user.get("role") != "admin":
        raise HTTPException(status_code=403, detail="Admin access required")
    
    existing = await db.regulated_assets.find_one({"id": asset_id})
    if not existing:
        raise HTTPException(status_code=404, detail="Asset not found")
    
    update_data = {k: v for k, v in asset.model_dump().items() if v is not None}
    update_data["updated_at"] = datetime.now(timezone.utc).isoformat()
    
    await db.regulated_assets.update_one({"id": asset_id}, {"$set": update_data})
    
    updated = await db.regulated_assets.find_one({"id": asset_id}, {"_id": 0})
    return updated

@assets_router.delete("/{asset_id}")
async def delete_asset(asset_id: str, user: dict = Depends(get_current_user)):
    """Delete an asset (soft delete, Admin only)"""
    if user.get("role") != "admin":
        raise HTTPException(status_code=403, detail="Admin access required")
    
    result = await db.regulated_assets.update_one(
        {"id": asset_id},
        {"$set": {"is_active": False, "updated_at": datetime.now(timezone.utc).isoformat()}}
    )
    
    if result.modified_count == 0:
        raise HTTPException(status_code=404, detail="Asset not found")
    
    return {"message": "Asset deleted successfully"}

@assets_router.get("/stats/summary")
async def get_assets_stats(user: dict = Depends(get_current_user)):
    """Get summary statistics for assets"""
    total = await db.regulated_assets.count_documents({"is_active": True})
    by_type = await db.regulated_assets.aggregate([
        {"$match": {"is_active": True}},
        {"$group": {"_id": "$type", "count": {"$sum": 1}}}
    ]).to_list(length=100)
    by_country = await db.regulated_assets.aggregate([
        {"$match": {"is_active": True}},
        {"$group": {"_id": "$country", "count": {"$sum": 1}}}
    ]).to_list(length=100)
    by_market = await db.regulated_assets.aggregate([
        {"$match": {"is_active": True}},
        {"$group": {"_id": "$market", "count": {"$sum": 1}}}
    ]).to_list(length=100)
    
    return {
        "total": total,
        "by_type": {item["_id"]: item["count"] for item in by_type if item["_id"]},
        "by_country": {item["_id"]: item["count"] for item in by_country if item["_id"]},
        "by_market": {MARKET_LABELS.get(item["_id"], item["_id"]): item["count"] for item in by_market if item["_id"]}
    }

# ============ SECTOR ANALYSIS ============

sector_analysis_status = {"running": False}

async def _search_sector_news() -> str:
    """Search for global sector news using DuckDuckGo"""
    from ddgs import DDGS
    
    month_year = datetime.now().strftime('%B %Y')
    queries = [
        f"stock market sectors performance today bullish bearish {month_year}",
        f"best performing sectors stock market this week {month_year}",
        f"worst performing sectors stock market decline {month_year}",
        f"sector rotation trends global economy {month_year}",
        f"technology energy healthcare finance sector outlook {month_year}",
    ]
    
    all_results = []
    ddgs = DDGS()
    for q in queries:
        try:
            results = list(ddgs.text(q, max_results=5))
            all_results.extend(results)
        except Exception:
            pass
    
    if not all_results:
        return ""
    
    news_text = "--- ACTUALITÉS SECTORIELLES EN DIRECT ---\n"
    seen = set()
    for r in all_results:
        title = r.get('title', '')
        if title and title not in seen:
            seen.add(title)
            news_text += f"• {title}\n  {r.get('body', '')[:400]}\n  Source: {r.get('href', '')}\n\n"
    return news_text


async def _analyze_sectors_with_model(model_key: str, news_context: str) -> dict:
    """Call a single AI model to analyze sector trends"""
    from emergentintegrations.llm.chat import LlmChat, UserMessage
    import json
    import re
    
    model_configs = {
        "gpt-5.2": ("openai", "gpt-5.2"),
        "gemini-3-flash": ("gemini", "gemini-3-flash-preview"),
        "claude-sonnet-4.5": ("anthropic", "claude-sonnet-4-5-20250929")
    }
    
    provider, model_name = model_configs.get(model_key, ("openai", "gpt-5.2"))
    
    system_prompt = """Tu es un analyste financier expert spécialisé dans l'analyse sectorielle mondiale.

À partir des actualités fournies, identifie les secteurs HAUSSIERS (bullish) et BAISSIERS (bearish).

Réponds en JSON strict :
{
    "bullish": [
        {"sector": "Nom du secteur", "reason": "Explication détaillée (2-3 phrases) avec des données concrètes tirées des actualités"},
        ...
    ],
    "bearish": [
        {"sector": "Nom du secteur", "reason": "Explication détaillée (2-3 phrases) avec des données concrètes tirées des actualités"},
        ...
    ]
}

Règles :
- Liste 4 à 8 secteurs haussiers et 4 à 8 secteurs baissiers
- Base tes analyses UNIQUEMENT sur les actualités fournies
- Donne des raisons concrètes avec des chiffres quand disponibles
- Secteurs exemples : Technologie, Énergie, Santé, Finance, Immobilier, Consommation, Industrie, Matériaux, Télécoms, Utilities, Défense, Luxe, Automobile, Semi-conducteurs, etc."""
    
    try:
        chat = LlmChat(
            api_key=EMERGENT_LLM_KEY,
            session_id=f"sectors_{model_key}_{uuid.uuid4().hex[:8]}",
            system_message=system_prompt
        ).with_model(provider, model_name)
        
        user_prompt = f"""Analyse les actualités sectorielles ci-dessous et identifie les secteurs haussiers et baissiers avec explications détaillées.

{news_context}

Réponds en JSON avec les secteurs haussiers (bullish) et baissiers (bearish)."""
        
        response_text = await chat.send_message(UserMessage(text=user_prompt))
        
        json_match = re.search(r'\{[\s\S]*\}', response_text)
        if json_match:
            return json.loads(json_match.group())
    except Exception as e:
        logger.error(f"Sector analysis with {model_key} failed: {e}")
    
    return {"bullish": [], "bearish": []}


async def _combine_sector_results(model_results: list, news_context: str) -> dict:
    """Use GPT-5.2 to combine and synthesize results from all 3 models"""
    from emergentintegrations.llm.chat import LlmChat, UserMessage
    import json
    import re
    
    combined_input = ""
    for i, (model_name, result) in enumerate(model_results):
        combined_input += f"\n--- Analyse de {model_name} ---\n"
        combined_input += f"Haussiers: {json.dumps(result.get('bullish', []), ensure_ascii=False)}\n"
        combined_input += f"Baissiers: {json.dumps(result.get('bearish', []), ensure_ascii=False)}\n"
    
    system_prompt = """Tu es un analyste financier senior. Tu reçois les analyses sectorielles de 3 modèles IA différents.

Ton rôle : combiner, synthétiser et produire un résultat final consolidé.

Réponds en JSON strict :
{
    "bullish": [
        {"sector": "Nom du secteur", "score": 8, "reason": "Synthèse des 3 analyses en 2-3 phrases avec données concrètes", "sources_count": 2}
    ],
    "bearish": [
        {"sector": "Nom du secteur", "score": 3, "reason": "Synthèse des 3 analyses en 2-3 phrases avec données concrètes", "sources_count": 2}
    ],
    "summary": "Résumé global de 2-3 phrases sur les tendances sectorielles du moment"
}

Règles :
- score : 1 (très baissier) à 10 (très haussier) — les haussiers doivent avoir score >= 6, les baissiers <= 4
- sources_count : nombre de modèles qui ont mentionné ce secteur (1, 2 ou 3)
- Priorise les secteurs mentionnés par plusieurs modèles (consensus fort)
- Trie les haussiers par score décroissant, les baissiers par score croissant
- Maximum 8 secteurs par catégorie
- Le summary doit être informatif et synthétique"""
    
    try:
        chat = LlmChat(
            api_key=EMERGENT_LLM_KEY,
            session_id=f"sectors_combine_{uuid.uuid4().hex[:8]}",
            system_message=system_prompt
        ).with_model("openai", "gpt-5.2")
        
        user_prompt = f"""Voici les analyses sectorielles de 3 modèles IA basées sur les actualités en direct :

{combined_input}

Combine et synthétise ces analyses pour produire un résultat final consolidé avec scores et explications."""
        
        response_text = await chat.send_message(UserMessage(text=user_prompt))
        
        json_match = re.search(r'\{[\s\S]*\}', response_text)
        if json_match:
            return json.loads(json_match.group())
    except Exception as e:
        logger.error(f"Sector combination failed: {e}")
    
    return {"bullish": [], "bearish": [], "summary": "Erreur lors de la synthèse"}


@sectors_router.get("/latest")
async def get_latest_sector_analysis(user: dict = Depends(get_current_user)):
    """Get the latest cached sector analysis"""
    result = await db.sector_analyses.find_one(
        {},
        {"_id": 0},
        sort=[("created_at", -1)]
    )
    if not result:
        return {"data": None, "message": "Aucune analyse disponible. Lancez une analyse."}
    return {"data": result}


@sectors_router.post("/analyze")
async def analyze_sectors(user: dict = Depends(get_current_user)):
    """Start sector analysis as background task"""
    if sector_analysis_status["running"]:
        return {"message": "Analyse déjà en cours...", "status": "running"}
    
    asyncio.create_task(_run_sector_analysis(user["user_id"]))
    return {"message": "Analyse sectorielle lancée en arrière-plan", "status": "started"}


async def _run_sector_analysis(user_id: str):
    """Background task: web search → 3 models → GPT-5.2 combination → cache"""
    sector_analysis_status["running"] = True
    try:
        # Step 1: Web search for sector news
        news_context = await _search_sector_news()
        if not news_context:
            logger.error("No sector news found")
            return
        
        # Step 2: Run all 3 models in parallel
        models = ["gpt-5.2", "gemini-3-flash", "claude-sonnet-4.5"]
        raw_results = await asyncio.gather(
            *[_analyze_sectors_with_model(m, news_context) for m in models]
        )
        model_results = list(zip(models, raw_results))
        
        # Step 3: GPT-5.2 combines results
        final_result = await _combine_sector_results(model_results, news_context)
        
        # Step 4: Cache in MongoDB
        doc = {
            "bullish": final_result.get("bullish", []),
            "bearish": final_result.get("bearish", []),
            "summary": final_result.get("summary", ""),
            "models_used": models,
            "model_raw_results": {m: r for m, r in model_results},
            "created_at": datetime.now(timezone.utc).isoformat(),
            "user_id": user_id
        }
        await db.sector_analyses.insert_one(doc)
        logger.info("Sector analysis completed and cached")
    except Exception as e:
        logger.error(f"Sector analysis failed: {e}")
    finally:
        sector_analysis_status["running"] = False


@sectors_router.get("/status")
async def get_sector_status(user: dict = Depends(get_current_user)):
    """Check if analysis is running"""
    return {"running": sector_analysis_status["running"]}


# ============ COMMODITIES ============

COMMODITIES_LIST = [
    {"ticker": "GC=F", "name": "Or", "category": "Métaux précieux", "unit": "USD/oz"},
    {"ticker": "SI=F", "name": "Argent", "category": "Métaux précieux", "unit": "USD/oz"},
    {"ticker": "PL=F", "name": "Platine", "category": "Métaux précieux", "unit": "USD/oz"},
    {"ticker": "PA=F", "name": "Palladium", "category": "Métaux précieux", "unit": "USD/oz"},
    {"ticker": "CL=F", "name": "Pétrole WTI", "category": "Énergie", "unit": "USD/baril"},
    {"ticker": "BZ=F", "name": "Pétrole Brent", "category": "Énergie", "unit": "USD/baril"},
    {"ticker": "NG=F", "name": "Gaz naturel", "category": "Énergie", "unit": "USD/MMBtu"},
    {"ticker": "RB=F", "name": "Essence", "category": "Énergie", "unit": "USD/gallon"},
    {"ticker": "HO=F", "name": "Fioul", "category": "Énergie", "unit": "USD/gallon"},
    {"ticker": "HG=F", "name": "Cuivre", "category": "Métaux industriels", "unit": "USD/lb"},
    {"ticker": "ALI=F", "name": "Aluminium", "category": "Métaux industriels", "unit": "USD/t"},
    {"ticker": "ZN=F", "name": "Zinc", "category": "Métaux industriels", "unit": "USD/lb"},
    {"ticker": "ZW=F", "name": "Blé", "category": "Agriculture", "unit": "USD/boisseau"},
    {"ticker": "ZC=F", "name": "Maïs", "category": "Agriculture", "unit": "USD/boisseau"},
    {"ticker": "ZS=F", "name": "Soja", "category": "Agriculture", "unit": "USD/boisseau"},
    {"ticker": "SB=F", "name": "Sucre", "category": "Agriculture", "unit": "USD/lb"},
    {"ticker": "KC=F", "name": "Café", "category": "Agriculture", "unit": "USD/lb"},
    {"ticker": "CC=F", "name": "Cacao", "category": "Agriculture", "unit": "USD/t"},
    {"ticker": "CT=F", "name": "Coton", "category": "Agriculture", "unit": "USD/lb"},
    {"ticker": "LBS=F", "name": "Bois", "category": "Agriculture", "unit": "USD/1000bf"},
    {"ticker": "OJ=F", "name": "Jus d'orange", "category": "Agriculture", "unit": "USD/lb"},
    {"ticker": "LC=F", "name": "Bétail", "category": "Agriculture", "unit": "USD/lb"},
    {"ticker": "LE=F", "name": "Bétail vivant", "category": "Agriculture", "unit": "USD/lb"},
    {"ticker": "HE=F", "name": "Porc maigre", "category": "Agriculture", "unit": "USD/lb"},
    {"ticker": "UX1!=F", "name": "Uranium", "category": "Énergie", "unit": "USD/lb"},
]

commodity_analysis_status = {"running": False}


@commodities_router.post("/seed")
async def seed_commodities(user: dict = Depends(get_current_user)):
    """Seed commodities collection from known list + validate with yfinance"""
    import yfinance as yf

    inserted = 0
    updated = 0
    tickers = [c["ticker"] for c in COMMODITIES_LIST]

    try:
        data = yf.download(tickers, period="5d", progress=False, threads=True)
    except Exception:
        data = None

    for item in COMMODITIES_LIST:
        ticker = item["ticker"]
        valid = True
        if data is not None:
            try:
                if len(tickers) == 1:
                    closes = data["Close"]
                else:
                    if ticker not in data["Close"].columns:
                        valid = False
                        continue
                    closes = data["Close"][ticker]
                if closes.dropna().empty:
                    valid = False
            except Exception:
                valid = False

        if not valid:
            continue

        doc = {
            "ticker": ticker,
            "name": item["name"],
            "category": item["category"],
            "unit": item["unit"],
            "is_active": True,
        }

        existing = await db.commodities.find_one({"ticker": ticker})
        if existing:
            await db.commodities.update_one({"ticker": ticker}, {"$set": doc})
            updated += 1
        else:
            doc["id"] = f"comm_{uuid.uuid4().hex[:12]}"
            doc["created_at"] = datetime.now(timezone.utc).isoformat()
            await db.commodities.insert_one(doc)
            inserted += 1

    return {"message": f"Matières premières: {inserted} ajoutées, {updated} mises à jour", "total": inserted + updated}


@commodities_router.get("/list")
async def list_commodities(
    category: Optional[str] = None,
    search: Optional[str] = None,
    sort_by: str = "name",
    sort_order: str = "asc",
    variation_period: str = "1d",
    user: dict = Depends(get_current_user)
):
    """List all commodities with cached prices and scores"""
    query = {"is_active": True}
    if category:
        query["category"] = category
    if search:
        query["$or"] = [
            {"ticker": {"$regex": re.escape(search), "$options": "i"}},
            {"name": {"$regex": re.escape(search), "$options": "i"}}
        ]

    change_field_map = {
        "1d": "cached_change_1d", "5d": "cached_change_5d", "1mo": "cached_change_1mo",
        "3mo": "cached_change_3mo", "6mo": "cached_change_6mo", "1y": "cached_change_1y",
    }

    if sort_by == "price":
        mongo_sort = "cached_price"
    elif sort_by == "change":
        mongo_sort = change_field_map.get(variation_period, "cached_change_1d")
    elif sort_by == "score_market":
        mongo_sort = "score_market"
    elif sort_by == "score_technical":
        mongo_sort = "score_technical"
    else:
        mongo_sort = sort_by

    direction = 1 if sort_order == "asc" else -1
    cursor = db.commodities.find(query, {"_id": 0}).sort(mongo_sort, direction)
    items = await cursor.to_list(length=100)

    change_field = change_field_map.get(variation_period, "cached_change_1d")
    for item in items:
        item["current_price"] = item.get("cached_price")
        item["change_percent"] = item.get(change_field)

    sample = await db.commodities.find_one({"price_updated_at": {"$exists": True}}, {"_id": 0, "price_updated_at": 1})

    return {
        "commodities": items,
        "total": len(items),
        "variation_period": variation_period,
        "sort_by": sort_by,
        "sort_order": sort_order,
        "price_updated_at": sample.get("price_updated_at") if sample else None,
    }


@commodities_router.post("/update-prices")
async def update_commodity_prices(user: dict = Depends(get_current_user)):
    """Update commodity price cache"""
    import yfinance as yf

    items = await db.commodities.find({"is_active": True}, {"_id": 0, "ticker": 1}).to_list(length=None)
    tickers = [i["ticker"] for i in items]
    if not tickers:
        return {"message": "Aucune matière première"}

    days_back_map = {"1d": 1, "5d": 5, "1mo": 21, "3mo": 63, "6mo": 126, "1y": 252}

    try:
        data = yf.download(tickers, period="2y", progress=False, threads=True)
        for ticker in tickers:
            try:
                if len(tickers) == 1:
                    closes = data["Close"]
                else:
                    if ticker not in data["Close"].columns:
                        continue
                    closes = data["Close"][ticker]
                closes = closes.dropna()
                if len(closes) == 0:
                    continue

                current = float(closes.iloc[-1])
                update_fields = {
                    "cached_price": round(current, 2),
                    "price_updated_at": datetime.now(timezone.utc).isoformat()
                }
                for period_key, days in days_back_map.items():
                    idx = min(days, len(closes) - 1)
                    if idx > 0:
                        compare = float(closes.iloc[-idx - 1])
                        if compare and not pd.isna(compare) and compare != 0:
                            change = ((current - compare) / compare) * 100
                            update_fields[f"cached_change_{period_key}"] = round(change, 2)

                await db.commodities.update_one({"ticker": ticker}, {"$set": update_fields})
            except Exception as e:
                logger.debug(f"Commodity price error {ticker}: {e}")
    except Exception as e:
        logger.error(f"Commodity price fetch error: {e}")

    return {"message": f"Prix mis à jour pour {len(tickers)} matières premières"}


@commodities_router.post("/analyze")
async def analyze_commodities(user: dict = Depends(get_current_user)):
    """Run AI sentiment + technical analysis on all commodities (background)"""
    if commodity_analysis_status["running"]:
        return {"message": "Analyse déjà en cours", "status": "running"}
    asyncio.create_task(_run_commodity_analysis(user["user_id"]))
    return {"message": "Analyse des matières premières lancée", "status": "started"}


@commodities_router.get("/analysis-status")
async def commodity_analysis_status_endpoint(user: dict = Depends(get_current_user)):
    return {"running": commodity_analysis_status["running"]}


async def _run_commodity_analysis(user_id: str):
    """Background: technical analysis + AI sentiment for each commodity"""
    from emergentintegrations.llm.chat import LlmChat, UserMessage
    from ddgs import DDGS
    import json as json_module
    import re

    commodity_analysis_status["running"] = True
    try:
        items = await db.commodities.find({"is_active": True}, {"_id": 0}).to_list(length=None)
        if not items:
            return

        # 1. Technical score for each commodity
        for item in items:
            tech_indicators, tech_ctx = calculate_technical_indicators(item["ticker"])
            tech_score = calculate_technical_score(tech_indicators) if tech_indicators else 5
            await db.commodities.update_one(
                {"ticker": item["ticker"]},
                {"$set": {"score_technical": tech_score, "tech_updated_at": datetime.now(timezone.utc).isoformat()}}
            )

        # 2. AI sentiment analysis (batch all commodities)
        names = [f"{i['name']} ({i['ticker']})" for i in items]
        names_str = ", ".join(names)

        # Web search for commodity news
        ddgs = DDGS()
        news_texts = []
        for q in [
            f"commodity prices today market analysis {datetime.now().strftime('%B %Y')}",
            f"gold oil copper wheat market outlook {datetime.now().strftime('%B %Y')}",
            f"commodities bull bear sentiment {datetime.now().strftime('%B %Y')}",
        ]:
            try:
                results = list(ddgs.text(q, max_results=5))
                for r in results:
                    news_texts.append(f"• {r.get('title','')}: {r.get('body','')[:300]}")
            except Exception:
                pass

        news_context = "\n".join(news_texts[:20])

        prompt = f"""Analyse le sentiment de marché pour chaque matière première listée ci-dessous.
Utilise les actualités fournies pour évaluer la tendance.

Matières premières: {names_str}

Actualités récentes:
{news_context}

Réponds en JSON strict:
{{
  "analyses": [
    {{"ticker": "GC=F", "score_market": 7, "sentiment": "Haussier", "reason": "Explication courte 1-2 phrases"}},
    ...
  ]
}}

Règles:
- score_market de 1 (très baissier) à 10 (très haussier)
- sentiment: "Haussier", "Baissier", ou "Neutre"
- Donne une raison spécifique basée sur les actualités pour chaque matière
- Inclus TOUTES les matières premières listées"""

        # Call 3 models in parallel
        model_configs = [
            ("openai", "gpt-5.2"),
            ("gemini", "gemini-3-flash-preview"),
            ("anthropic", "claude-sonnet-4-5-20250929"),
        ]

        async def call_model(provider, model):
            try:
                chat = LlmChat(
                    api_key=EMERGENT_LLM_KEY,
                    session_id=f"comm_{provider}_{uuid.uuid4().hex[:8]}",
                    system_message="Tu es un analyste expert en matières premières. Réponds en JSON uniquement."
                ).with_model(provider, model)
                resp = await chat.send_message(UserMessage(text=prompt))
                match = re.search(r'\{[\s\S]*\}', resp)
                if match:
                    return json_module.loads(match.group())
            except Exception as e:
                logger.error(f"Commodity AI {provider} error: {e}")
            return {"analyses": []}

        results = await asyncio.gather(*[call_model(p, m) for p, m in model_configs])

        # Combine: average scores from all models, GPT-5.2 synthesizes reasons
        ticker_scores = {}
        for result in results:
            for entry in result.get("analyses", []):
                t = entry.get("ticker", "")
                if t not in ticker_scores:
                    ticker_scores[t] = {"scores": [], "sentiments": [], "reasons": []}
                ticker_scores[t]["scores"].append(entry.get("score_market", 5))
                ticker_scores[t]["sentiments"].append(entry.get("sentiment", "Neutre"))
                ticker_scores[t]["reasons"].append(entry.get("reason", ""))

        # GPT-5.2 synthesis
        synthesis_input = json_module.dumps(ticker_scores, ensure_ascii=False)
        try:
            synth_chat = LlmChat(
                api_key=EMERGENT_LLM_KEY,
                session_id=f"comm_synth_{uuid.uuid4().hex[:8]}",
                system_message="Tu synthétises les analyses de 3 modèles IA sur les matières premières. Réponds en JSON."
            ).with_model("openai", "gpt-5.2")

            synth_prompt = f"""Voici les analyses de 3 modèles IA pour chaque matière première:
{synthesis_input}

Pour chaque ticker, produis un score final et une synthèse.
JSON:
{{
  "analyses": [
    {{"ticker": "GC=F", "score_market": 7, "sentiment": "Haussier", "reason": "Synthèse 1-2 phrases"}},
    ...
  ]
}}"""
            synth_resp = await synth_chat.send_message(UserMessage(text=synth_prompt))
            match = re.search(r'\{[\s\S]*\}', synth_resp)
            if match:
                final = json_module.loads(match.group())
                for entry in final.get("analyses", []):
                    await db.commodities.update_one(
                        {"ticker": entry["ticker"]},
                        {"$set": {
                            "score_market": entry.get("score_market", 5),
                            "sentiment": entry.get("sentiment", "Neutre"),
                            "sentiment_reason": entry.get("reason", ""),
                            "sentiment_updated_at": datetime.now(timezone.utc).isoformat()
                        }}
                    )
        except Exception as e:
            logger.error(f"Commodity synthesis error: {e}")
            # Fallback: use averaged scores
            for ticker, data in ticker_scores.items():
                avg = round(sum(data["scores"]) / len(data["scores"])) if data["scores"] else 5
                await db.commodities.update_one(
                    {"ticker": ticker},
                    {"$set": {
                        "score_market": avg,
                        "sentiment": "Haussier" if avg >= 6 else ("Baissier" if avg <= 4 else "Neutre"),
                        "sentiment_reason": data["reasons"][0] if data["reasons"] else "",
                        "sentiment_updated_at": datetime.now(timezone.utc).isoformat()
                    }}
                )

        logger.info("Commodity analysis complete")
    except Exception as e:
        logger.error(f"Commodity analysis failed: {e}")
    finally:
        commodity_analysis_status["running"] = False


# ============ SETTINGS & AUTOMATIONS ============

DEFAULT_AI_CONFIG = {
    "recherche": {"models": ["gpt-5.2"], "combiner": "gpt-5.2"},
    "suggestions": {"models": ["gpt-5.2"], "combiner": "gpt-5.2"},
    "secteurs": {"models": ["gpt-5.2", "gemini-3-flash", "claude-sonnet-4.5"], "combiner": "gpt-5.2"}
}

DEFAULT_AUTOMATIONS = {
    "scan_assets": {"enabled": False, "frequency": "daily", "last_run": None, "last_result": None, "next_run": None},
    "update_prices": {"enabled": False, "frequency": "6h", "last_run": None, "last_result": None, "next_run": None},
    "sector_analysis": {"enabled": False, "frequency": "daily", "last_run": None, "last_result": None, "next_run": None},
    "commodity_analysis": {"enabled": False, "frequency": "daily", "last_run": None, "last_result": None, "next_run": None},
}

# Global automation state
automation_tasks = {}
automation_logs = {"scan_assets": [], "update_prices": [], "sector_analysis": [], "commodity_analysis": []}


async def _get_user_settings(user_id: str) -> dict:
    settings = await db.user_settings.find_one({"user_id": user_id}, {"_id": 0})
    if not settings:
        settings = {
            "user_id": user_id,
            "ai_config": DEFAULT_AI_CONFIG,
            "automations": DEFAULT_AUTOMATIONS.copy(),
            "notifications": True,
            "language": "fr",
        }
        await db.user_settings.insert_one(settings)
        settings.pop("_id", None)
    else:
        # Merge any missing automation keys from DEFAULT_AUTOMATIONS
        updated = False
        if "automations" not in settings:
            settings["automations"] = DEFAULT_AUTOMATIONS.copy()
            updated = True
        else:
            for key, default_val in DEFAULT_AUTOMATIONS.items():
                if key not in settings["automations"]:
                    settings["automations"][key] = default_val.copy()
                    updated = True
        if updated:
            await db.user_settings.update_one(
                {"user_id": user_id},
                {"$set": {"automations": settings["automations"]}}
            )
    return settings


@settings_router.get("/")
async def get_settings(user: dict = Depends(get_current_user)):
    settings = await _get_user_settings(user["user_id"])
    return settings


@settings_router.put("/ai-config")
async def update_ai_config(config: dict = Body(...), user: dict = Depends(get_current_user)):
    """Update AI model configuration per feature"""
    await db.user_settings.update_one(
        {"user_id": user["user_id"]},
        {"$set": {"ai_config": config}},
        upsert=True
    )
    return {"message": "Configuration IA mise à jour", "ai_config": config}


@settings_router.put("/automations")
async def update_automations(automations: dict = Body(...), user: dict = Depends(get_current_user)):
    """Update automation settings"""
    await db.user_settings.update_one(
        {"user_id": user["user_id"]},
        {"$set": {"automations": automations}},
        upsert=True
    )
    # Reschedule automations
    await _schedule_automations(automations)
    return {"message": "Automatismes mis à jour", "automations": automations}


@settings_router.put("/preferences")
async def update_preferences(prefs: dict = Body(...), user: dict = Depends(get_current_user)):
    """Update general preferences"""
    update_fields = {}
    if "notifications" in prefs:
        update_fields["notifications"] = prefs["notifications"]
    if "language" in prefs:
        update_fields["language"] = prefs["language"]
    if update_fields:
        await db.user_settings.update_one(
            {"user_id": user["user_id"]},
            {"$set": update_fields},
            upsert=True
        )
    return {"message": "Préférences mises à jour"}


@settings_router.get("/automation-logs")
async def get_automation_logs(user: dict = Depends(get_current_user)):
    """Get recent automation logs"""
    return {"logs": automation_logs}


@settings_router.post("/run-automation/{name}")
async def run_automation_manually(name: str, user: dict = Depends(get_current_user)):
    """Manually trigger an automation task"""
    if name not in AUTO_RUNNERS:
        raise HTTPException(status_code=400, detail=f"Automatisme inconnu: {name}")
    if sector_analysis_status.get("running") and name == "sector_analysis":
        return {"message": "Analyse sectorielle déjà en cours", "status": "running"}
    if price_update_status.get("running") and name == "update_prices":
        return {"message": "Mise à jour des prix déjà en cours", "status": "running"}

    async def _run():
        runner = AUTO_RUNNERS[name]
        await runner()

    asyncio.create_task(_run())
    return {"message": f"Automatisme '{name}' lancé en arrière-plan", "status": "started"}


# ============ AUTOMATION SCHEDULER ============

async def _run_auto_scan():
    """Auto-scan for new assets"""
    log_entry = {"started_at": datetime.now(timezone.utc).isoformat(), "type": "scan_assets"}
    try:
        from scraper import scrape_all_assets
        assets = scrape_all_assets()
        inserted = 0
        for asset_data in assets:
            existing = await db.regulated_assets.find_one({"ticker": asset_data["ticker"]})
            if not existing:
                asset_data["id"] = f"asset_{uuid.uuid4().hex[:12]}"
                asset_data["created_at"] = datetime.now(timezone.utc).isoformat()
                asset_data["updated_at"] = datetime.now(timezone.utc).isoformat()
                await db.regulated_assets.insert_one(asset_data)
                inserted += 1
        log_entry["result"] = f"{inserted} nouveaux actifs ajoutés sur {len(assets)} scannés"
        log_entry["success"] = True
        # Update automation last_run in all user settings
        await db.user_settings.update_many(
            {"automations.scan_assets.enabled": True},
            {"$set": {
                "automations.scan_assets.last_run": datetime.now(timezone.utc).isoformat(),
                "automations.scan_assets.last_result": log_entry["result"]
            }}
        )
    except Exception as e:
        log_entry["result"] = str(e)
        log_entry["success"] = False
    log_entry["finished_at"] = datetime.now(timezone.utc).isoformat()
    automation_logs["scan_assets"].append(log_entry)
    automation_logs["scan_assets"] = automation_logs["scan_assets"][-10:]


async def _run_auto_price_update():
    """Auto-update price cache"""
    log_entry = {"started_at": datetime.now(timezone.utc).isoformat(), "type": "update_prices"}
    try:
        await update_price_cache()
        cached = await db.regulated_assets.count_documents({"cached_price": {"$exists": True, "$ne": None}})
        log_entry["result"] = f"Prix mis à jour pour {cached} actifs"
        log_entry["success"] = True
        await db.user_settings.update_many(
            {"automations.update_prices.enabled": True},
            {"$set": {
                "automations.update_prices.last_run": datetime.now(timezone.utc).isoformat(),
                "automations.update_prices.last_result": log_entry["result"]
            }}
        )
    except Exception as e:
        log_entry["result"] = str(e)
        log_entry["success"] = False
    log_entry["finished_at"] = datetime.now(timezone.utc).isoformat()
    automation_logs["update_prices"].append(log_entry)
    automation_logs["update_prices"] = automation_logs["update_prices"][-10:]


async def _run_auto_sector_analysis():
    """Auto-run sector analysis"""
    log_entry = {"started_at": datetime.now(timezone.utc).isoformat(), "type": "sector_analysis"}
    try:
        await _run_sector_analysis("system")
        log_entry["result"] = "Analyse sectorielle terminée"
        log_entry["success"] = True
        await db.user_settings.update_many(
            {"automations.sector_analysis.enabled": True},
            {"$set": {
                "automations.sector_analysis.last_run": datetime.now(timezone.utc).isoformat(),
                "automations.sector_analysis.last_result": log_entry["result"]
            }}
        )
    except Exception as e:
        log_entry["result"] = str(e)
        log_entry["success"] = False
    log_entry["finished_at"] = datetime.now(timezone.utc).isoformat()
    automation_logs["sector_analysis"].append(log_entry)
    automation_logs["sector_analysis"] = automation_logs["sector_analysis"][-10:]


async def _run_auto_commodity_analysis():
    """Auto-run commodity analysis"""
    log_entry = {"started_at": datetime.now(timezone.utc).isoformat(), "type": "commodity_analysis"}
    try:
        await _run_commodity_analysis("system")
        log_entry["result"] = "Analyse matières premières terminée"
        log_entry["success"] = True
        await db.user_settings.update_many(
            {"automations.commodity_analysis.enabled": True},
            {"$set": {
                "automations.commodity_analysis.last_run": datetime.now(timezone.utc).isoformat(),
                "automations.commodity_analysis.last_result": log_entry["result"]
            }}
        )
    except Exception as e:
        log_entry["result"] = str(e)
        log_entry["success"] = False
    log_entry["finished_at"] = datetime.now(timezone.utc).isoformat()
    automation_logs["commodity_analysis"].append(log_entry)
    automation_logs["commodity_analysis"] = automation_logs["commodity_analysis"][-10:]


FREQ_SECONDS = {"1h": 3600, "6h": 21600, "12h": 43200, "daily": 86400, "weekly": 604800}
AUTO_RUNNERS = {"scan_assets": _run_auto_scan, "update_prices": _run_auto_price_update, "sector_analysis": _run_auto_sector_analysis, "commodity_analysis": _run_auto_commodity_analysis}


async def _automation_loop(name: str, frequency: str):
    """Run an automation task on a schedule"""
    interval = FREQ_SECONDS.get(frequency, 86400)
    while True:
        try:
            await asyncio.sleep(interval)
            logger.info(f"Running scheduled automation: {name}")
            runner = AUTO_RUNNERS.get(name)
            if runner:
                await runner()
        except asyncio.CancelledError:
            break
        except Exception as e:
            logger.error(f"Automation {name} error: {e}")


async def _schedule_automations(automations: dict):
    """Start/stop automation loops based on settings"""
    for name, config in automations.items():
        # Cancel existing task
        if name in automation_tasks and automation_tasks[name]:
            automation_tasks[name].cancel()
            automation_tasks[name] = None
        
        if config.get("enabled") and name in AUTO_RUNNERS:
            freq = config.get("frequency", "daily")
            automation_tasks[name] = asyncio.create_task(_automation_loop(name, freq))
            logger.info(f"Scheduled automation: {name} every {freq}")


# Include routers
api_router.include_router(auth_router)
api_router.include_router(consensus_router)
api_router.include_router(assets_router)
api_router.include_router(sectors_router)
api_router.include_router(commodities_router)
api_router.include_router(settings_router)
app.include_router(api_router)

app.add_middleware(
    CORSMiddleware,
    allow_credentials=True,
    allow_origins=os.environ.get('CORS_ORIGINS', '*').split(','),
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.on_event("shutdown")
async def shutdown_db_client():
    client.close()

@app.on_event("startup")
async def startup_auto_price_update():
    """Auto-update price cache on startup if cache is empty or stale"""
    try:
        cached_count = await db.regulated_assets.count_documents({"cached_price": {"$exists": True, "$ne": None}})
        if cached_count == 0:
            total = await db.regulated_assets.count_documents({"is_active": True})
            if total > 0:
                logger.info("No cached prices found, starting background price update...")
                asyncio.create_task(update_price_cache())
    except Exception as e:
        logger.warning(f"Startup price check failed: {e}")
