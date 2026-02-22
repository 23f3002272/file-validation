from fastapi import FastAPI, File, UploadFile, HTTPException, Header
from fastapi.middleware.cors import CORSMiddleware
import pandas as pd
import io
from typing import List

app = FastAPI()

# Enable CORS for POST from any origin
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["POST"],
    allow_headers=["*"],
)

# Your specific token
VALID_TOKEN = "l14irpv4w3izywta"
MAX_SIZE_BYTES = 55 * 1024  # 55KB
ALLOWED_EXTENSIONS = {".csv", ".json", ".txt"}

@app.post("/upload/")
async def validate_and_process_file(
    file: UploadFile = File(...),
    x_upload_token_4197: str = Header(None)
):
    # Step 1: Authentication check (401 if fails)
    if not x_upload_token_4197 or x_upload_token_4197 != VALID_TOKEN:
        raise HTTPException(status_code=401, detail="Unauthorized - Invalid token")
    
    # Step 2: File type check (400 if fails)
    file_ext = "." + file.filename.split(".")[-1].lower()
    if file_ext not in ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=400, 
            detail=f"Invalid file type. Allowed: {', '.join(ALLOWED_EXTENSIONS)}"
        )
    
    # Step 3: Size check (413 if fails) - read content first
    contents = await file.read()
    if len(contents) > MAX_SIZE_BYTES:
        raise HTTPException(status_code=413, detail="File too large (max 55KB)")
    
    # Only process CSV files (per success response spec)
    if file_ext != ".csv":
        return {"message": "File validated successfully (non-CSV)"}
    
    # Step 4: Process CSV and compute stats
    try:
        df = pd.read_csv(io.BytesIO(contents))
        
        # Extract stats
        rows = len(df)
        columns = df.columns.tolist()
        total_value = df['value'].sum() if 'value' in df.columns else 0
        
        # Category counts (assuming 'category' column exists)
        category_counts = df['category'].value_counts().to_dict()
        
        return {
            "email": "23f3002272@ds.study.iitm.ac.in",  # Your student email
            "filename": file.filename,
            "rows": rows,
            "columns": columns,
            "totalValue": float(total_value),  # Ensure float
            "categoryCounts": category_counts
        }
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Invalid CSV: {str(e)}")
