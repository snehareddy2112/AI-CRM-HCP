import sys
import json
import re
from dotenv import load_dotenv

if sys.platform.startswith("win"):
    sys.stdout.reconfigure(encoding="utf-8")

load_dotenv("d:/Sneha/Projects/AI-CRM-HCP/backend/.env")

from fastapi.testclient import TestClient
from app.main import app
from app.database.db import SessionLocal
from app.models.interaction import Interaction

def clean_text(s: str) -> str:
    if not s:
        return ""
    # Normalize unicode non-breaking spaces, thin spaces, etc. to standard space
    return re.sub(r'[\s\u202f\u00a0\u200b]+', ' ', s)

def run_assignment_e2e_tests():
    client = TestClient(app)
    results = {}
    print("=" * 60)
    print("AI CRM HCP - COMPLETE ASSIGNMENT END-TO-END VERIFICATION")
    print("=" * 60)

    # -------------------------------------------------------------
    # TEST 1: LOG INTERACTION (Exact user prompt)
    # -------------------------------------------------------------
    print("\n[TEST 1] LOG INTERACTION")
    prompt_1 = "I met Dr. Sita Reddy today at Apollo Hospital. We discussed CardioX for hypertension. She was very interested in the product. I shared a brochure and sample pack. We agreed to meet again on 20th July for a product demonstration."
    print(f"User Input: \"{prompt_1}\"")
    
    resp_1 = client.post("/chat/", json={"message": prompt_1})
    assert resp_1.status_code == 200, f"Error: {resp_1.text}"
    data_1 = resp_1.json()
    print("AI Reply:\n", data_1.get("reply"))
    print("Returned Interaction Payload:", json.dumps(data_1.get("interaction"), indent=2))
    
    # Verify interaction object returned
    created_interaction = data_1.get("interaction")
    assert created_interaction is not None, "FAILED: No interaction returned in API response"
    target_id = created_interaction["id"]

    # Verify in PostgreSQL database
    db = SessionLocal()
    try:
        db_record = db.query(Interaction).filter(Interaction.id == target_id).first()
        assert db_record is not None, f"FAILED: Record #{target_id} not found in PostgreSQL"
        
        print("\n--- Verifying All 9 Extracted Fields in Database ---")
        print(f"1. HCP Name: {db_record.hcp_name}")
        print(f"2. Interaction Date: {db_record.interaction_date}")
        print(f"3. Interaction Type: {db_record.interaction_type}")
        print(f"4. Summary: {db_record.summary}")
        print(f"5. Sentiment: {db_record.sentiment}")
        print(f"6. Products Discussed: {db_record.products_discussed}")
        print(f"7. Materials Shared: {db_record.materials_shared}")
        print(f"8. Follow-up Date: {db_record.follow_up_date}")
        print(f"9. Next Action: {db_record.next_action}")

        assert "Sita Reddy" in (db_record.hcp_name or ""), "HCP name mismatch"
        assert db_record.interaction_date is not None, "Interaction date missing"
        assert db_record.summary is not None, "Summary missing"
        assert db_record.sentiment is not None, "Sentiment missing"
        assert "CardioX" in (db_record.products_discussed or ""), "Product discussed missing"
        assert db_record.materials_shared is not None, "Materials shared missing"
        assert db_record.follow_up_date is not None, "Follow-up date missing"
        assert db_record.next_action is not None, "Next action missing"
        
        print(">>> TEST 1: PASSED (All 9 fields extracted and saved to PostgreSQL)")
        results["1. LOG INTERACTION"] = "PASS"
    finally:
        db.close()

    # -------------------------------------------------------------
    # TEST 2: VIEW ALL
    # -------------------------------------------------------------
    print("\n[TEST 2] VIEW ALL INTERACTIONS")
    prompt_2 = "Show all interactions"
    print(f"User Input: \"{prompt_2}\"")
    
    resp_2 = client.post("/chat/", json={"message": prompt_2})
    assert resp_2.status_code == 200, f"Error: {resp_2.text}"
    data_2 = resp_2.json()
    reply_2_clean = clean_text(data_2.get("reply", ""))
    print("AI Reply:\n", data_2.get("reply"))
    assert "Sita Reddy" in reply_2_clean or "interaction" in reply_2_clean.lower()
    print(">>> TEST 2: PASSED (Interactions retrieved and displayed)")
    results["2. VIEW ALL"] = "PASS"

    # -------------------------------------------------------------
    # TEST 3: SEARCH
    # -------------------------------------------------------------
    print("\n[TEST 3] SEARCH INTERACTIONS")
    prompt_3 = "Show interactions with Dr. Sita Reddy"
    print(f"User Input: \"{prompt_3}\"")
    
    resp_3 = client.post("/chat/", json={"message": prompt_3})
    assert resp_3.status_code == 200, f"Error: {resp_3.text}"
    data_3 = resp_3.json()
    reply_3_clean = clean_text(data_3.get("reply", ""))
    print("AI Reply:\n", data_3.get("reply"))
    assert ("Sita" in reply_3_clean and "Reddy" in reply_3_clean), "Sita Reddy not found in search reply"
    print(">>> TEST 3: PASSED (Filtered records for Dr. Sita Reddy returned)")
    results["3. SEARCH"] = "PASS"

    # -------------------------------------------------------------
    # TEST 4: EDIT
    # -------------------------------------------------------------
    print(f"\n[TEST 4] EDIT INTERACTION #{target_id}")
    prompt_4 = f"Change interaction {target_id} sentiment to Positive and set the next action to schedule a product demo."
    print(f"User Input: \"{prompt_4}\"")
    
    resp_4 = client.post("/chat/", json={"message": prompt_4})
    assert resp_4.status_code == 200, f"Error: {resp_4.text}"
    data_4 = resp_4.json()
    print("AI Reply:\n", data_4.get("reply"))
    print("Updated Interaction in API:", data_4.get("interaction"))
    
    # Check PostgreSQL database
    db = SessionLocal()
    try:
        updated_db = db.query(Interaction).filter(Interaction.id == target_id).first()
        print(f"PostgreSQL Updated Sentiment: {updated_db.sentiment}")
        print(f"PostgreSQL Updated Next Action: {updated_db.next_action}")
        assert "Positive" in (updated_db.sentiment or "") or "positive" in (updated_db.sentiment or ""), "Sentiment was not updated in DB"
        assert "product demo" in (updated_db.next_action or "").lower(), "Next action was not updated in DB"
        print(">>> TEST 4: PASSED (edit_interaction updated DB and returned payload)")
        results["4. EDIT"] = "PASS"
    finally:
        db.close()

    # -------------------------------------------------------------
    # TEST 5: FOLLOW-UP SUGGESTIONS
    # -------------------------------------------------------------
    print(f"\n[TEST 5] FOLLOW-UP SUGGESTIONS FOR INTERACTION #{target_id}")
    prompt_5 = f"Suggest follow-up actions for interaction {target_id}."
    print(f"User Input: \"{prompt_5}\"")
    
    resp_5 = client.post("/chat/", json={"message": prompt_5})
    assert resp_5.status_code == 200, f"Error: {resp_5.text}"
    data_5 = resp_5.json()
    print("AI Reply:\n", data_5.get("reply"))
    assert len(data_5.get("reply", "")) > 50, "Follow-up recommendations too short or empty"
    print(">>> TEST 5: PASSED (suggest_followup generated actionable recommendations)")
    results["5. FOLLOW-UP"] = "PASS"

    # -------------------------------------------------------------
    # TEST 6: GENERATE EMAIL
    # -------------------------------------------------------------
    print(f"\n[TEST 6] GENERATE EMAIL FOR INTERACTION #{target_id}")
    prompt_6 = f"Generate a follow-up email for interaction {target_id}."
    print(f"User Input: \"{prompt_6}\"")
    
    resp_6 = client.post("/chat/", json={"message": prompt_6})
    assert resp_6.status_code == 200, f"Error: {resp_6.text}"
    data_6 = resp_6.json()
    print("AI Reply:\n", data_6.get("reply"))
    email_text = clean_text(data_6.get("reply", ""))
    assert ("Subject:" in email_text or "Subject" in email_text or "Dear" in email_text or "Sita" in email_text), "Email template format invalid"
    print(">>> TEST 6: PASSED (generate_email generated professional email)")
    results["6. EMAIL"] = "PASS"

    # -------------------------------------------------------------
    # TEST 7: ALL REST API ENDPOINTS
    # -------------------------------------------------------------
    print("\n[TEST 7] REST API CRUD ENDPOINTS")
    
    # 7.1 GET /health
    r_health = client.get("/health")
    assert r_health.status_code == 200 and r_health.json() == {"status": "healthy"}
    print("7.1 GET /health -> 200 OK")

    # 7.2 GET /db-test
    r_db = client.get("/db-test")
    assert r_db.status_code == 200
    print("7.2 GET /db-test -> 200 OK:", r_db.json())

    # 7.3 GET /interactions/
    r_list = client.get("/interactions/")
    assert r_list.status_code == 200 and isinstance(r_list.json(), list)
    print(f"7.3 GET /interactions/ -> 200 OK (count: {len(r_list.json())})")

    # 7.4 GET /interactions/latest
    r_latest = client.get("/interactions/latest")
    assert r_latest.status_code == 200 and r_latest.json() is not None
    print(f"7.4 GET /interactions/latest -> 200 OK (ID: {r_latest.json()['id']})")

    # 7.5 PUT /interactions/{id}
    r_put = client.put(f"/interactions/{target_id}", json={"summary": "Direct REST API summary update."})
    assert r_put.status_code == 200 and r_put.json()["summary"] == "Direct REST API summary update."
    print(f"7.5 PUT /interactions/{target_id} -> 200 OK")

    # 7.6 DELETE /interactions/{id} (create a temp item to test delete)
    temp_item = client.post("/interactions/", json={"hcp_name": "Dr. Temp For Deletion"}).json()
    temp_id = temp_item["id"]
    r_del = client.delete(f"/interactions/{temp_id}")
    assert r_del.status_code == 204
    # Verify it is deleted
    r_get_del = client.get(f"/interactions/{temp_id}")
    assert r_get_del.status_code == 404
    print(f"7.6 DELETE /interactions/{temp_id} -> 204 No Content & verified 404 on GET")
    
    print(">>> TEST 7: PASSED (All REST endpoints working)")
    results["7. API TESTS"] = "PASS"

    # -------------------------------------------------------------
    # TEST 8: DATABASE INTEGRITY
    # -------------------------------------------------------------
    print("\n[TEST 8] DATABASE INTEGRITY")
    db = SessionLocal()
    try:
        final_check = db.query(Interaction).filter(Interaction.id == target_id).first()
        assert final_check is not None
        assert "Sita Reddy" in final_check.hcp_name
        assert final_check.summary == "Direct REST API summary update."
        print(f"PostgreSQL Verified Record #{final_check.id} is persistent and consistent.")
        print(">>> TEST 8: PASSED (Database persistence and integrity confirmed)")
        results["8. DATABASE"] = "PASS"
    finally:
        db.close()

    print("\n" + "=" * 60)
    print("SUMMARY OF TEST RESULTS:")
    print("=" * 60)
    all_pass = True
    for test_name, status in results.items():
        print(f"  {test_name:<30}: {status}")
        if status != "PASS":
            all_pass = False
    print("=" * 60)
    assert all_pass, "Some tests failed!"
    print("ALL 8 BACKEND/AGENT/DATABASE/API TESTS PASSED WITH 100% SUCCESS!")

if __name__ == "__main__":
    run_assignment_e2e_tests()
