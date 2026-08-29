import os
import sys
import codecs
from dotenv import load_dotenv

# Ensure UTF-8 output on Windows console
if sys.platform.startswith("win"):
    sys.stdout.reconfigure(encoding="utf-8")

load_dotenv("d:/Sneha/Projects/AI-CRM-HCP/backend/.env")

from app.database.db import SessionLocal
from app.models.interaction import Interaction
from app.schemas.interaction import InteractionCreate
from app.services.interaction_service import (
    create_interaction,
    get_all_interactions,
    get_latest_interaction,
    get_interaction_by_id,
    update_interaction,
    search_interactions_db,
)
from app.agent.tools import (
    log_interaction,
    search_interactions,
    edit_interaction,
    suggest_followup,
    generate_email,
)
from app.agent.graph import agent
from fastapi.testclient import TestClient
from app.main import app

def test_everything():
    print("==================================================")
    print("STARTING FULL END-TO-END VERIFICATION TEST SUITE")
    print("==================================================")

    # 1. Test Database Direct CRUD
    print("\n[TEST 1] Testing Database CRUD via interaction_service...")
    db = SessionLocal()
    try:
        sample = InteractionCreate(
            hcp_name="Dr. Test Specialist",
            interaction_date="2026-08-29",
            interaction_type="Meeting",
            summary="Initial clinical meeting discussing efficacy of CardioPlus.",
            sentiment="Positive",
            products_discussed="CardioPlus 50mg",
            materials_shared="Phase 2 trial study",
            follow_up_date="2026-09-12",
            next_action="Send Phase 3 update"
        )
        created = create_interaction(db, sample)
        print(f"[OK] Created Interaction ID: {created.id} for {created.hcp_name}")
        assert created.id is not None
        assert created.hcp_name == "Dr. Test Specialist"

        # Search test
        found = search_interactions_db(db, hcp_name="Test Specialist")
        assert len(found) > 0
        print(f"[OK] Search found {len(found)} record(s)")

        # Update test
        updated = update_interaction(db, created.id, {"sentiment": "Very Positive", "next_action": "Schedule dinner symposium"})
        assert updated.sentiment == "Very Positive"
        print(f"[OK] Updated Interaction sentiment to: {updated.sentiment}")
    finally:
        db.close()

    # 2. Test Tool: log_interaction via Agent / LangGraph
    print("\n[TEST 2] Testing log_interaction Tool...")
    log_res = log_interaction.invoke({
        "message": "Met Dr. Amanda Martinez today at Metro Clinic. Discussed NeuroCalm 10mg. Doctor was hesitant about side effects. Provided clinical safety data sheet. Agreed to follow up next Friday to review patient case studies."
    })
    print("Log Interaction Tool Output:", log_res)
    assert "success" in log_res
    assert "Amanda Martinez" in log_res
    print("[OK] log_interaction passed!")

    # 3. Test Tool: search_interactions
    print("\n[TEST 3] Testing search_interactions Tool...")
    search_res = search_interactions.invoke({"hcp_name": "Amanda Martinez"})
    print("Search Output:", search_res)
    assert "Amanda Martinez" in search_res
    print("[OK] search_interactions passed!")

    # 4. Test Tool: edit_interaction
    print("\n[TEST 4] Testing edit_interaction Tool...")
    edit_res = edit_interaction.invoke({
        "interaction_id": "latest",
        "sentiment": "Neutral",
        "next_action": "Deliver 5 samples and schedule peer review discussion"
    })
    print("Edit Output:", edit_res)
    assert "success" in edit_res
    print("[OK] edit_interaction passed!")

    # 5. Test Tool: suggest_followup
    print("\n[TEST 5] Testing suggest_followup Tool...")
    followup_res = suggest_followup.invoke({"interaction_id": "latest"})
    print("Followup Output (sample):\n", followup_res[:200], "...")
    assert len(followup_res) > 20
    print("[OK] suggest_followup passed!")

    # 6. Test Tool: generate_email
    print("\n[TEST 6] Testing generate_email Tool...")
    email_res = generate_email.invoke({"interaction_id": "latest"})
    print("Email Output (sample):\n", email_res[:200], "...")
    assert "Subject:" in email_res or "Dear" in email_res
    print("[OK] generate_email passed!")

    # 7. Test Agent LangGraph end-to-end natural language request
    print("\n[TEST 7] Testing Full LangGraph Agent via natural language invocation...")
    agent_output = agent.invoke({
        "messages": [
            {
                "role": "user",
                "content": "I had a phone call with Dr. Rajesh Kumar on 2026-08-28 regarding CardioVance. Sentiment was very positive. Shared digital brochure. Scheduled follow-up on 2026-09-10 to sign the formulary agreement."
            }
        ]
    })
    print("Agent reply:", agent_output["messages"][-1].content)
    assert len(agent_output["messages"]) >= 2
    print("[OK] Agent end-to-end natural language logging passed!")

    # 8. Test FastAPI TestClient
    print("\n[TEST 8] Testing FastAPI Endpoints...")
    client = TestClient(app)

    # Health check
    health_resp = client.get("/health")
    assert health_resp.status_code == 200
    print("[OK] GET /health: 200 OK")

    # DB test
    db_resp = client.get("/db-test")
    assert db_resp.status_code == 200
    print("[OK] GET /db-test:", db_resp.json())

    # Get latest
    latest_resp = client.get("/interactions/latest")
    assert latest_resp.status_code == 200
    print("[OK] GET /interactions/latest returned ID:", latest_resp.json()["id"], latest_resp.json()["hcp_name"])

    # Chat endpoint
    chat_resp = client.post("/chat/", json={"message": "Suggest follow-up actions for Dr. Rajesh Kumar"})
    assert chat_resp.status_code == 200
    chat_data = chat_resp.json()
    print("[OK] POST /chat/ Reply:", chat_data["reply"][:150], "...")
    assert "reply" in chat_data

    print("\n==================================================")
    print("ALL TESTS PASSED SUCCESSFULLY!")
    print("==================================================")

if __name__ == "__main__":
    test_everything()
