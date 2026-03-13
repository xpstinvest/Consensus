from fastapi import FastAPI, APIRouter, HTTPException, Depends, Request, Response
from fastapi.security import HTTPBearer
from dotenv import load_dotenv
from starlette.middleware.cors import CORSMiddleware
from motor.motor_asyncio import AsyncIOMotorClient
import os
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
    
    try:
        ticker = yf.Ticker(symbol)
        hist = ticker.history(period=period)
        
        if hist.empty:
            raise HTTPException(status_code=404, detail=f"No data found for {symbol}")
        
        # Get current info
        info = ticker.info
        
        # Format data for chart
        chart_data = []
        for date, row in hist.iterrows():
            chart_data.append({
                "date": date.strftime("%Y-%m-%d"),
                "open": round(row["Open"], 2),
                "high": round(row["High"], 2),
                "low": round(row["Low"], 2),
                "close": round(row["Close"], 2),
                "volume": int(row["Volume"])
            })
        
        # Calculate change
        if len(chart_data) >= 2:
            first_close = chart_data[0]["close"]
            last_close = chart_data[-1]["close"]
            change = last_close - first_close
            change_percent = (change / first_close) * 100 if first_close > 0 else 0
        else:
            change = 0
            change_percent = 0
        
        return {
            "symbol": symbol.upper(),
            "name": info.get("shortName", info.get("longName", symbol)),
            "currency": info.get("currency", "USD"),
            "current_price": round(info.get("currentPrice", info.get("regularMarketPrice", chart_data[-1]["close"] if chart_data else 0)), 2),
            "change": round(change, 2),
            "change_percent": round(change_percent, 2),
            "period": period,
            "data": chart_data
        }
        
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
        raise HTTPException(status_code=400, detail="Ticker already in watchlist")
    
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

# Include routers
api_router.include_router(auth_router)
api_router.include_router(consensus_router)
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
