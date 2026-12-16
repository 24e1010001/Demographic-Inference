import json
import sys
from pathlib import Path

def validate_segmentation_payload(payload: dict) -> list[str]:
    """
    Kiểm tra tính hợp lệ của JSON trả về từ Backend API / AI Model
    cho đề tài Dynamic Behavioral Customer Segmentation.
    """
    errors = []

    required_top = ["user_id", "behavior_metrics", "clustering", "business_segment"]
    for field in required_top:
        if field not in payload:
            errors.append(f"Thiếu trường cấp cao: '{field}'")
    if errors:
        return errors

    # 1. Kiểm tra 4 chỉ số hành vi 30 ngày
    metrics = payload["behavior_metrics"]
    for key in ["visit_freq", "interaction_depth", "spending_range", "cart_abandon_rate"]:
        val = metrics.get(key)
        if not isinstance(val, (int, float)) or val < 0:
            errors.append(f"behavior_metrics.{key} phải là số >= 0, nhận được: {val}")

    abandon = metrics.get("cart_abandon_rate")
    if isinstance(abandon, (int, float)) and not (0.0 <= abandon <= 1.0):
        errors.append(f"cart_abandon_rate phải nằm trong [0.0, 1.0], nhận được: {abandon}")

    # 2. Kiểm tra kết quả K-Means (3-5 cụm: 0..4) & DBSCAN thử nghiệm
    clustering = payload["clustering"]
    k_cluster = clustering.get("kmeans_cluster")
    if not isinstance(k_cluster, int) or not (0 <= k_cluster <= 4):
        errors.append(f"kmeans_cluster phải nằm trong khoảng 0..4 (3-5 cụm), nhận được: {k_cluster}")

    dbscan_val = clustering.get("dbscan_cluster")
    if dbscan_val is not None and (not isinstance(dbscan_val, int) or dbscan_val < -1):
        errors.append("dbscan_cluster phải là số nguyên >= -1")

    # 3. Kiểm tra nhãn nghiệp vụ & hành động áp dụng
    seg = payload["business_segment"]
    if not seg.get("segment_label") or not isinstance(seg["segment_label"], str):
        errors.append("Thiếu tên phân khúc nghiệp vụ (business_segment.segment_label)")
    if not seg.get("recommended_action") or not isinstance(seg["recommended_action"], str):
        errors.append("Thiếu gợi ý ưu đãi/nhắc mua (business_segment.recommended_action)")

    return errors

if __name__ == "__main__":
    sample_file = Path(__file__).parent / "mock_api_responses.json"
    with open(sample_file, "r", encoding="utf-8") as f:
        samples = json.load(f)

    all_passed = True
    for idx, item in enumerate(samples, 1):
        errs = validate_segmentation_payload(item)
        if errs:
            all_passed = False
            print(f"[FAIL] Mẫu #{idx} ({item.get('user_id')}): {errs}")
        else:
            print(f"[PASS] Mẫu #{idx} ({item.get('user_id')}): Đạt chuẩn phân khúc động!")

    sys.exit(0 if all_passed else 1)
