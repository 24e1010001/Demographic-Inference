import json
import sys
from pathlib import Path

REF_PATH = Path(__file__).parent / "cod_ps_reference_2024.json"

def load_reference():
    with open(REF_PATH, "r", encoding="utf-8") as f:
        return json.load(f)

def validate_prediction_payload(payload: dict) -> list[str]:
    """
    Kiểm tra tính hợp lệ của JSON trả về từ Backend API / AI Model
    so với chuẩn dữ liệu COD-PS Việt Nam 2024 và phân khúc tuổi của nhóm AI.
    """
    ref = load_reference()
    valid_pcodes = set(ref["provinces"].keys())
    # Khớp với 4 phân khúc độ tuổi tiêu dùng trong demographic_enference.ipynb
    valid_ages = {"15_24", "25_34", "35_54", "55_plus"}
    valid_genders = set(ref["metadata"]["valid_genders"])
    errors = []

    required_top = ["user_id", "behavior_metrics", "clustering", "demographic_inference"]
    for field in required_top:
        if field not in payload:
            errors.append(f"Thiếu trường cấp cao: '{field}'")
    if errors:
        return errors

    clustering = payload["clustering"]
    if not isinstance(clustering.get("kmeans_cluster"), int) or clustering["kmeans_cluster"] < 0:
        errors.append("clustering.kmeans_cluster phải là số nguyên >= 0")

    dbscan_val = clustering.get("dbscan_cluster")
    is_outlier = clustering.get("is_outlier")
    if not isinstance(dbscan_val, int) or dbscan_val < -1:
        errors.append("clustering.dbscan_cluster phải là số nguyên >= -1 (-1 là nhiễu)")
    if dbscan_val == -1 and is_outlier is not True:
        errors.append("Logic sai: dbscan_cluster == -1 nhưng is_outlier không phải True")
    if dbscan_val != -1 and is_outlier is True:
        errors.append("Logic sai: dbscan_cluster != -1 nhưng is_outlier lại là True")

    demo = payload["demographic_inference"]
    gender = demo.get("inferred_gender")
    if gender not in valid_genders:
        errors.append(f"inferred_gender '{gender}' không hợp lệ (chỉ nhận {valid_genders})")

    age_group = demo.get("inferred_age_group")
    if age_group not in valid_ages:
        errors.append(f"inferred_age_group '{age_group}' không khớp 4 phân khúc tuổi tiêu dùng {valid_ages}")

    pcode = demo.get("inferred_adm1_pcode")
    if pcode not in valid_pcodes:
        errors.append(f"inferred_adm1_pcode '{pcode}' không tồn tại trong 63 tỉnh/thành COD-PS")
    else:
        expected_name = ref["provinces"][pcode]["adm1_vi"]
        actual_name = demo.get("adm1_name_vi")
        if actual_name and actual_name != expected_name:
            errors.append(f"Sai tên tỉnh cho mã {pcode}: nhận '{actual_name}', chuẩn là '{expected_name}'")

    for prob_key in ["gender_prob", "age_prob", "location_prob"]:
        val = demo.get(prob_key)
        if val is not None and (not isinstance(val, (int, float)) or not (0.0 <= val <= 1.0)):
            errors.append(f"{prob_key} phải nằm trong khoảng [0.0, 1.0], nhận được: {val}")

    return errors

if __name__ == "__main__":
    sample_file = Path(__file__).parent / "mock_api_responses.json"
    with open(sample_file, "r", encoding="utf-8") as f:
        samples = json.load(f)

    all_passed = True
    for idx, item in enumerate(samples, 1):
        errs = validate_prediction_payload(item)
        if errs:
            all_passed = False
            print(f"[FAIL] Mẫu #{idx} ({item.get('user_id')}): {errs}")
        else:
            print(f"[PASS] Mẫu #{idx} ({item.get('user_id')}): Hợp lệ chuẩn COD-PS!")

    sys.exit(0 if all_passed else 1)
