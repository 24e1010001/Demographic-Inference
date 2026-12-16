import json
import sys
from pathlib import Path

VALID_AGE_GROUPS = {"15_24", "25_34", "35_54", "55_plus"}
VALID_GENDERS = {"M", "F"}
VALID_REGIONS = {"Major_City", "Province"}


def validate_full_pipeline_payload(payload: dict) -> list[str]:
    """
    Kiểm tra tính hợp lệ của JSON trả về từ Backend API / AI Model
    cho hệ thống Phân khúc hành vi động & Suy luận ngược nhân khẩu học.
    """
    errors = []

    required_top = [
        "user_id",
        "behavior_metrics",
        "clustering",
        "business_segment",
        "demographic_inference",
    ]
    for field in required_top:
        if field not in payload:
            errors.append(f"Thiếu trường cấp cao: '{field}'")
    if errors:
        return errors

    # 1. Kiểm tra 4 chỉ số hành vi 30 ngày (khớp với notebook DemographicInferenceAI)
    metrics = payload["behavior_metrics"]
    for key in ["access_freq", "interaction_depth", "spending_amplitude", "cart_abandon_rate"]:
        val = metrics.get(key)
        if not isinstance(val, (int, float)) or val < 0:
            errors.append(f"behavior_metrics.{key} phải là số >= 0, nhận được: {val}")

    abandon = metrics.get("cart_abandon_rate")
    if isinstance(abandon, (int, float)) and not (0.0 <= abandon <= 1.0):
        errors.append(f"cart_abandon_rate phải nằm trong [0.0, 1.0], nhận được: {abandon}")

    # 2. Kiểm tra kết quả K-Means (0..4) & DBSCAN (>= -1)
    clustering = payload["clustering"]
    k_cluster = clustering.get("kmeans_cluster")
    if not isinstance(k_cluster, int) or not (0 <= k_cluster <= 4):
        errors.append(f"kmeans_cluster phải nằm trong khoảng 0..4, nhận được: {k_cluster}")

    dbscan_val = clustering.get("dbscan_cluster")
    if dbscan_val is not None and (not isinstance(dbscan_val, int) or dbscan_val < -1):
        errors.append("dbscan_cluster phải là số nguyên >= -1")

    if dbscan_val == -1 and clustering.get("is_outlier") is not True:
        errors.append("Khi dbscan_cluster == -1 thì is_outlier phải là True")

    # 3. Kiểm tra Tầng 1: Nhãn nghiệp vụ & hành động áp dụng
    seg = payload["business_segment"]
    if not seg.get("segment_label") or not isinstance(seg["segment_label"], str):
        errors.append("Thiếu tên phân khúc nghiệp vụ (business_segment.segment_label)")
    if not seg.get("recommended_action") or not isinstance(seg["recommended_action"], str):
        errors.append("Thiếu gợi ý ưu đãi/nhắc mua (business_segment.recommended_action)")

    # 4. Kiểm tra Tầng 2: Kết quả suy luận nhân khẩu học & phân phối xác suất
    demo = payload["demographic_inference"]
    if demo.get("age_group") not in VALID_AGE_GROUPS:
        errors.append(f"age_group không hợp lệ: {demo.get('age_group')}")
    if demo.get("gender") not in VALID_GENDERS:
        errors.append(f"gender không hợp lệ: {demo.get('gender')}")
    if demo.get("region") not in VALID_REGIONS:
        errors.append(f"region không hợp lệ: {demo.get('region')}")

    probs = demo.get("probabilities", {})
    for target, valid_keys in [
        ("age_group", VALID_AGE_GROUPS),
        ("gender", VALID_GENDERS),
        ("region", VALID_REGIONS),
    ]:
        dist = probs.get(target)
        if not isinstance(dist, dict) or set(dist.keys()) != valid_keys:
            errors.append(f"probabilities.{target} thiếu hoặc sai nhãn lớp")
            continue
        total_p = sum(dist.values())
        if not (0.99 <= total_p <= 1.01):
            errors.append(f"Tổng xác suất probabilities.{target} phải bằng 1.0, hiện tại: {total_p:.4f}")

    return errors


if __name__ == "__main__":
    sample_file = Path(__file__).parent / "mock_api_responses.json"
    with open(sample_file, "r", encoding="utf-8") as f:
        samples = json.load(f)

    all_passed = True
    for idx, item in enumerate(samples, 1):
        errs = validate_full_pipeline_payload(item)
        if errs:
            all_passed = False
            print(f"[FAIL] Mẫu #{idx} ({item.get('user_id')}): {errs}")
        else:
            print(f"[PASS] Mẫu #{idx} ({item.get('user_id')}): Đạt chuẩn phân khúc động & suy luận nhân khẩu học!")

    sys.exit(0 if all_passed else 1)
