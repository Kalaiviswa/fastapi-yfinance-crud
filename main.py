# filename: main.py

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import yfinance as yf
from typing import List, Optional

app = FastAPI(title="Yahoo Finance CRUD API", description="Test CRUD operations using yfinance with FastAPI")

# ---------- Data Models ----------
class Stock(BaseModel):
    symbol: str
    alias: Optional[str] = None

class StockUpdate(BaseModel):
    alias: Optional[str] = None

# ---------- In-Memory Store ----------
stocks_db = {}  # e.g., {"AAPL": {"symbol": "AAPL", "alias": "Apple Inc"}}

@app.get("/")
def read_root():
    return {"message": "Welcome to the Yahoo Finance CRUD API! Visit /docs for Swagger UI."}

# ---------- CRUD Endpoints ----------

@app.post("/stocks/", response_model=Stock)
def create_stock(stock: Stock):
    """Add a new stock symbol."""
    symbol = stock.symbol.upper()
    if symbol in stocks_db:
        raise HTTPException(status_code=400, detail="Stock already exists")
    stocks_db[symbol] = stock.dict()
    return stocks_db[symbol]


@app.get("/stocks/", response_model=List[Stock])
def list_stocks():
    """List all stored stocks."""
    return list(stocks_db.values())


@app.get("/stocks/{symbol}")
def get_stock(symbol: str):
    """Fetch real-time stock info from Yahoo Finance."""
    symbol = symbol.upper()
    if symbol not in stocks_db:
        raise HTTPException(status_code=404, detail="Stock not found in database")
    
    ticker = yf.Ticker(symbol)
    info = ticker.info

    if not info or "regularMarketPrice" not in info:
        raise HTTPException(status_code=404, detail="Unable to fetch stock data")

    return {
        "symbol": symbol,
        "alias": stocks_db[symbol].get("alias"),
        "current_price": info.get("regularMarketPrice"),
        "currency": info.get("currency"),
        "market_cap": info.get("marketCap"),
        "previous_close": info.get("regularMarketPreviousClose"),
        "open": info.get("open"),
        "day_high": info.get("dayHigh"),
        "day_low": info.get("dayLow")
    }


@app.put("/stocks/{symbol}", response_model=Stock)
def update_stock(symbol: str, update: StockUpdate):
    """Update alias or metadata of a stock."""
    symbol = symbol.upper()
    if symbol not in stocks_db:
        raise HTTPException(status_code=404, detail="Stock not found")
    if update.alias:
        stocks_db[symbol]["alias"] = update.alias
    return stocks_db[symbol]


@app.delete("/stocks/{symbol}")
def delete_stock(symbol: str):
    """Delete a stock from the database."""
    symbol = symbol.upper()
    if symbol not in stocks_db:
        raise HTTPException(status_code=404, detail="Stock not found")
    del stocks_db[symbol]
    return {"message": f"Stock {symbol} deleted successfully"}
