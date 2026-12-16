import json
from pathlib import Path
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

app = FastAPI(title="Demographic Inference & Segmentation Mock API")

# Cho phép Frontend Dashboard gọi API không bị lỗi CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

MOCK_FILE = Path(__file__).parent / "mock_api_responses.json"


class BehaviorInput(BaseModel):
    user_id: str = "USR_DEMO"
    access_freq: float = Field(..., ge=0, description="Tần suất truy cập 30 ngày (>= 0)")
    interaction_depth: float = Field(..., ge=0, description="Độ sâu tương tác (>= 0)")
    spending_amplitude: float = Field(..., ge=0, description="Biên độ chi tiêu (>= 0)")
    cart_abandon_rate: float = Field(..., ge=0.0, le=1.0, description="Tỷ lệ bỏ giỏ hàng (0.0 - 1.0)")


@app.get("/health")
def health_check():
    return {"status": "ok", "mode": "mock"}


@app.get("/api/customers")
def get_mock_customers():
    if MOCK_FILE.exists():
        with open(MOCK_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    return {"message": "Không tìm thấy mock_api_responses.json"}


@app.post("/api/predict")
def predict_customer(data: BehaviorInput):
    # Mô phỏng logic phân cụm động & ngoại lai theo API Contract
    if data.cart_abandon_rate >= 0.7:
        kmeans_cluster = 1
        dbscan_cluster = 1
        is_outlier = False
        segment_label = "Khách hay bỏ giỏ hàng"
        recommended_action = "Gửi thông báo nhắc mua kèm mã giảm giá 10%"
        age_group, gender, region = "15_24", "F", "Major_City"
        probs = {
            "age_group": {"15_24": 0.55, "25_34": 0.30, "35_54": 0.10, "55_plus": 0.05},
            "gender": {"M": 0.35, "F": 0.65},
            "region": {"Major_City": 0.72, "Province": 0.28},
        }
    elif data.access_freq <= 2 and data.interaction_depth <= 1.5:
        kmeans_cluster = 2
        dbscan_cluster = -1
        is_outlier = True
        segment_label = "Khách ít tương tác"
        recommended_action = "Gửi chiến dịch kích hoạt lại (Re-engagement)"
        age_group, gender, region = "55_plus", "M", "Province"
        probs = {
            "age_group": {"15_24": 0.05, "25_34": 0.15, "35_54": 0.30, "55_plus": 0.50},
            "gender": {"M": 0.58, "F": 0.42},
            "region": {"Major_City": 0.30, "Province": 0.70},
        }
    else:
        kmeans_cluster = 0
        dbscan_cluster = 0
        is_outlier = False
        segment_label = "Khách chi tiêu cao"
        recommended_action = "Gửi ưu đãi VIP và tích điểm hạng thành viên"
        age_group, gender, region = "25_34", "M", "Major_City"
        probs = {
            "age_group": {"15_24": 0.15, "25_34": 0.55, "35_54": 0.25, "55_plus": 0.05},
            "gender": {"M": 0.60, "F": 0.40},
            "region": {"Major_City": 0.78, "Province": 0.22},
        }

    return {
        "user_id": data.user_id,
        "behavior_metrics": data.model_dump(exclude={"user_id"}),
        "clustering": {
            "kmeans_cluster": kmeans_cluster,
            "dbscan_cluster": dbscan_cluster,
            "is_outlier": is_outlier,
            "segment_label": segment_label,
            "recommended_action": recommended_action,
        },
        "demographic_inference": {
            "age_group": age_group,
            "gender": gender,
            "region": region,
            "probabilities": probs,
        },
    }
