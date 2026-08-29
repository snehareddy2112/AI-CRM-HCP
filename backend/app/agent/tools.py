from datetime import date
from typing import Optional, Union
import json
from langchain_core.tools import tool

from app.agent.extractor import extract_interaction
from app.agent.llm import llm
from app.database.db import SessionLocal
from app.schemas.interaction import InteractionCreate
from app.services.interaction_service import (
    create_interaction,
    get_all_interactions,
    get_interaction_by_id,
    get_latest_interaction,
    get_latest_interaction_for_hcp,
    search_interactions_db,
    update_interaction,
)


def _serialize_interaction(item) -> dict:
    if not item:
        return {}
    return {
        "id": item.id,
        "hcp_name": item.hcp_name or "",
        "interaction_date": str(item.interaction_date) if item.interaction_date else "",
        "interaction_type": item.interaction_type or "Meeting",
        "summary": item.summary or "",
        "sentiment": item.sentiment or "Neutral",
        "products_discussed": item.products_discussed or "",
        "materials_shared": item.materials_shared or "",
        "follow_up_date": str(item.follow_up_date) if item.follow_up_date else "",
        "next_action": item.next_action or "",
    }


def _resolve_target_interaction(db, interaction_id: Union[int, str] = "latest", hcp_name: str = ""):
    if str(interaction_id).lower() in ("latest", "0", "", "none", "last"):
        if hcp_name and hcp_name.strip():
            return get_latest_interaction_for_hcp(db, hcp_name)
        return get_latest_interaction(db)
    
    try:
        numeric_id = int(interaction_id)
        return get_interaction_by_id(db, numeric_id)
    except (ValueError, TypeError):
        # interaction_id might be doctor's name
        name_query = str(interaction_id).strip()
        record = get_latest_interaction_for_hcp(db, name_query)
        if not record and hcp_name:
            record = get_latest_interaction_for_hcp(db, hcp_name)
        return record


# --------------------------------------------------------
# 1. LOG INTERACTION
# --------------------------------------------------------
@tool
def log_interaction(message: str) -> str:
    """
    Log a new interaction with a healthcare professional (HCP) from natural language notes.
    Extracts HCP name, date, interaction type, discussion summary, sentiment, products discussed,
    materials shared, follow-up date, and next action, then saves directly to PostgreSQL.
    """
    extracted = extract_interaction(message)
    db = SessionLocal()
    try:
        interaction_create = InteractionCreate(
            hcp_name=extracted.hcp_name,
            interaction_date=extracted.interaction_date,
            interaction_type=extracted.interaction_type or "Meeting",
            summary=extracted.summary,
            sentiment=extracted.sentiment or "Neutral",
            products_discussed=extracted.products_discussed,
            materials_shared=extracted.materials_shared,
            follow_up_date=extracted.follow_up_date,
            next_action=extracted.next_action,
        )
        saved = create_interaction(db, interaction_create)
        serialized = _serialize_interaction(saved)
        
        result_payload = {
            "status": "success",
            "tool": "log_interaction",
            "reply": f"Interaction #{saved.id} with {saved.hcp_name} on {serialized['interaction_date'] or 'today'} has been successfully logged to the database.",
            "interaction": serialized,
        }
        return json.dumps(result_payload)
    except Exception as e:
        return json.dumps({
            "status": "error",
            "reply": f"Failed to log interaction: {str(e)}",
        })
    finally:
        db.close()


# --------------------------------------------------------
# 2. SEARCH / VIEW INTERACTIONS
# --------------------------------------------------------
@tool
def search_interactions(query: str = "", hcp_name: str = "") -> str:
    """
    Search or list existing HCP interaction records.
    Filters by doctor name or keywords in summary/products. If parameters are empty, returns all recent records.
    """
    db = SessionLocal()
    try:
        if hcp_name.strip() or query.strip():
            records = search_interactions_db(db, query=query, hcp_name=hcp_name)
        else:
            records = get_all_interactions(db, limit=15)

        if not records:
            return json.dumps({
                "status": "success",
                "count": 0,
                "message": "No matching interaction records found.",
                "interactions": [],
            })

        serialized_list = [_serialize_interaction(r) for r in records]
        return json.dumps({
            "status": "success",
            "count": len(serialized_list),
            "message": f"Found {len(serialized_list)} interaction record(s).",
            "interactions": serialized_list,
        })
    except Exception as e:
        return json.dumps({
            "status": "error",
            "message": f"Error searching interactions: {str(e)}",
            "interactions": [],
        })
    finally:
        db.close()


# --------------------------------------------------------
# 3. EDIT INTERACTION
# --------------------------------------------------------
@tool
def edit_interaction(
    interaction_id: Union[int, str] = "latest",
    hcp_name: str = "",
    interaction_date: str = "",
    interaction_type: str = "",
    summary: str = "",
    sentiment: str = "",
    products_discussed: str = "",
    materials_shared: str = "",
    follow_up_date: str = "",
    next_action: str = "",
) -> str:
    """
    Modify an existing interaction record. Specify the interaction_id (or 'latest' / doctor name)
    and provide the updated field values. Saves changes to PostgreSQL and updates the UI.
    """
    db = SessionLocal()
    try:
        target = _resolve_target_interaction(db, interaction_id, hcp_name)
        if not target:
            return json.dumps({
                "status": "error",
                "reply": f"Could not find interaction matching '{interaction_id}' to edit.",
            })

        updates = {}
        if hcp_name and hcp_name.strip():
            updates["hcp_name"] = hcp_name.strip()
        if interaction_date and interaction_date.strip():
            updates["interaction_date"] = interaction_date.strip()
        if interaction_type and interaction_type.strip():
            updates["interaction_type"] = interaction_type.strip()
        if summary and summary.strip():
            updates["summary"] = summary.strip()
        if sentiment and sentiment.strip():
            updates["sentiment"] = sentiment.strip()
        if products_discussed and products_discussed.strip():
            updates["products_discussed"] = products_discussed.strip()
        if materials_shared and materials_shared.strip():
            updates["materials_shared"] = materials_shared.strip()
        if follow_up_date and follow_up_date.strip():
            updates["follow_up_date"] = follow_up_date.strip()
        if next_action and next_action.strip():
            updates["next_action"] = next_action.strip()

        updated = update_interaction(db, target.id, updates)
        serialized = _serialize_interaction(updated)

        return json.dumps({
            "status": "success",
            "tool": "edit_interaction",
            "reply": f"Interaction #{updated.id} with {updated.hcp_name} has been updated successfully.",
            "interaction": serialized,
        })
    except Exception as e:
        return json.dumps({
            "status": "error",
            "reply": f"Error updating interaction: {str(e)}",
        })
    finally:
        db.close()


# --------------------------------------------------------
# 4. SUGGEST FOLLOW-UP
# --------------------------------------------------------
@tool
def suggest_followup(interaction_id: Union[int, str] = "latest", hcp_name: str = "") -> str:
    """
    Generate strategic, personalized follow-up suggestions for an HCP based on interaction history.
    """
    db = SessionLocal()
    try:
        interaction = _resolve_target_interaction(db, interaction_id, hcp_name)
        if not interaction:
            return "No interaction record found to base follow-up suggestions upon."

        prompt = f"""
You are an expert pharmaceutical sales strategist. Provide 3 specific, actionable, and high-impact follow-up recommendations for the sales representative based on this meeting record.

HCP Details:
- Doctor Name: {interaction.hcp_name}
- Interaction Date: {interaction.interaction_date or 'Recent'}
- Interaction Type: {interaction.interaction_type or 'Meeting'}
- Discussion Summary: {interaction.summary or 'N/A'}
- Sentiment: {interaction.sentiment or 'Neutral'}
- Products Discussed: {interaction.products_discussed or 'N/A'}
- Materials Shared: {interaction.materials_shared or 'N/A'}
- Scheduled Next Action: {interaction.next_action or 'N/A'}
- Follow-up Date: {interaction.follow_up_date or 'N/A'}

Provide:
1. **Immediate Follow-up Action**: Key asset or clinical information to send right away.
2. **Clinical / Educational Value-Add**: Specific trial data, patient case study, or safety profile to share next.
3. **Relationship / Next Interaction Strategy**: Recommended timing and agenda for the next touchpoint.
"""
        response = llm.invoke(prompt)
        return response.content
    finally:
        db.close()


# --------------------------------------------------------
# 5. GENERATE EMAIL
# --------------------------------------------------------
@tool
def generate_email(interaction_id: Union[int, str] = "latest", hcp_name: str = "") -> str:
    """
    Draft a professional, personalized follow-up email to the HCP referencing points discussed during the interaction.
    """
    db = SessionLocal()
    try:
        interaction = _resolve_target_interaction(db, interaction_id, hcp_name)
        if not interaction:
            return "No interaction record found to draft an email."

        prompt = f"""
You are a professional medical representative. Write a courteous, professional, and compliant follow-up email to the HCP.

Details:
- HCP Name: {interaction.hcp_name}
- Meeting Summary: {interaction.summary or 'Recent discussion'}
- Products Discussed: {interaction.products_discussed or 'Our therapeutic solutions'}
- Materials Shared / Promised: {interaction.materials_shared or 'Clinical study data'}
- Next Agreed Steps: {interaction.next_action or 'Continuing our clinical discussion'}
- Follow-up Timeline: {interaction.follow_up_date or 'in the coming days'}

Format the output clearly as:
**Subject:** [Compelling, professional subject line]

**Body:**
Dear {interaction.hcp_name},

[Email content thanking them for their time, summarizing key clinical points, attaching requested materials, and confirming next steps]

Best regards,
[Medical Representative]
"""
        response = llm.invoke(prompt)
        return response.content
    finally:
        db.close()