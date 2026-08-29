import "../styles/interaction.css";
import { useState } from "react";
import { useDispatch, useSelector } from "react-redux";
import type { RootState } from "../redux/store";
import { updateField, clearInteraction, setInteraction } from "../redux/interactionSlice";
import api from "../api/api";

export default function InteractionForm() {
  const dispatch = useDispatch();
  const interaction = useSelector((state: RootState) => state.interaction);
  const [saving, setSaving] = useState(false);
  const [statusMsg, setStatusMsg] = useState<{ text: string; type: "success" | "error" } | null>(null);

  const handleChange = (field: keyof typeof interaction, value: string) => {
    dispatch(updateField({ field, value }));
  };

  const handleSave = async () => {
    if (!interaction.hcp_name.trim()) {
      setStatusMsg({ text: "HCP Name is required to save.", type: "error" });
      return;
    }

    setSaving(true);
    setStatusMsg(null);

    try {
      if (interaction.id) {
        // Update existing record
        const res = await api.put(`/interactions/${interaction.id}`, interaction);
        dispatch(setInteraction(res.data));
        setStatusMsg({ text: `Interaction #${interaction.id} updated successfully!`, type: "success" });
      } else {
        // Create new record
        const res = await api.post("/interactions/", interaction);
        dispatch(setInteraction(res.data));
        setStatusMsg({ text: `New interaction #${res.data.id} created successfully!`, type: "success" });
      }
    } catch (err: unknown) {
      console.error(err);
      setStatusMsg({ text: "Failed to save interaction to database.", type: "error" });
    } finally {
      setSaving(false);
      setTimeout(() => setStatusMsg(null), 4000);
    }
  };

  const getSentimentClass = (sentiment?: string) => {
    const s = (sentiment || "").toLowerCase();
    if (s.includes("pos")) return "sentiment-positive";
    if (s.includes("neg")) return "sentiment-negative";
    return "sentiment-neutral";
  };

  return (
    <div className="crm-card interaction-form-card">
      <div className="card-header-bar">
        <div className="card-title-group">
          <span className="card-title">HCP Interaction Details</span>
          {interaction.id ? (
            <span className="record-badge active">Record #{interaction.id}</span>
          ) : (
            <span className="record-badge new">New Log</span>
          )}
        </div>

        <div className="form-actions">
          <button
            type="button"
            className="btn btn-secondary"
            onClick={() => dispatch(clearInteraction())}
            title="Reset Form"
          >
            Clear
          </button>
          <button
            type="button"
            className="btn btn-primary"
            onClick={handleSave}
            disabled={saving}
          >
            {saving ? "Saving..." : interaction.id ? "Update Record" : "Save Record"}
          </button>
        </div>
      </div>

      {statusMsg && (
        <div className={`status-banner ${statusMsg.type}`}>
          {statusMsg.text}
        </div>
      )}

      <div className="card-body">
        {/* Row 1: HCP Name & Interaction Type */}
        <div className="form-grid">
          <div className="form-group">
            <label htmlFor="hcp_name">HCP Name *</label>
            <input
              id="hcp_name"
              value={interaction.hcp_name || ""}
              placeholder="e.g. Dr. Sarah Jenkins"
              onChange={(e) => handleChange("hcp_name", e.target.value)}
            />
          </div>

          <div className="form-group">
            <label htmlFor="interaction_type">Interaction Type</label>
            <select
              id="interaction_type"
              value={interaction.interaction_type || "Meeting"}
              onChange={(e) => handleChange("interaction_type", e.target.value)}
            >
              <option value="Meeting">Meeting (In-Person)</option>
              <option value="Call">Phone Call</option>
              <option value="Email">Email / Virtual</option>
              <option value="Conference">Congress / Conference</option>
            </select>
          </div>
        </div>

        {/* Row 2: Date & Sentiment */}
        <div className="form-grid">
          <div className="form-group">
            <label htmlFor="interaction_date">Interaction Date</label>
            <input
              id="interaction_date"
              type="date"
              value={interaction.interaction_date || ""}
              onChange={(e) => handleChange("interaction_date", e.target.value)}
            />
          </div>

          <div className="form-group">
            <label htmlFor="sentiment">
              Sentiment
              {interaction.sentiment && (
                <span className={`sentiment-chip ${getSentimentClass(interaction.sentiment)}`}>
                  {interaction.sentiment}
                </span>
              )}
            </label>
            <select
              id="sentiment"
              value={interaction.sentiment || "Neutral"}
              onChange={(e) => handleChange("sentiment", e.target.value)}
            >
              <option value="Positive">Positive</option>
              <option value="Very Positive">Very Positive</option>
              <option value="Neutral">Neutral</option>
              <option value="Negative">Negative</option>
              <option value="Hesitant">Hesitant</option>
            </select>
          </div>
        </div>

        {/* Topics / Summary */}
        <div className="form-group full">
          <label htmlFor="summary">Discussion Summary / Topics Discussed</label>
          <textarea
            id="summary"
            rows={4}
            value={interaction.summary || ""}
            placeholder="Key discussion points, clinical inquiries, doctor feedback..."
            onChange={(e) => handleChange("summary", e.target.value)}
          />
        </div>

        <div className="section-divider">
          <span>Product & Clinical Collateral</span>
        </div>

        {/* Products Discussed & Materials Shared */}
        <div className="form-grid">
          <div className="form-group">
            <label htmlFor="products_discussed">Products Discussed</label>
            <input
              id="products_discussed"
              value={interaction.products_discussed || ""}
              placeholder="e.g. Cardivox 20mg, OncoShield"
              onChange={(e) => handleChange("products_discussed", e.target.value)}
            />
          </div>

          <div className="form-group">
            <label htmlFor="materials_shared">Materials / Samples Shared</label>
            <input
              id="materials_shared"
              value={interaction.materials_shared || ""}
              placeholder="e.g. Phase 3 trial reprint, Dosage Guide"
              onChange={(e) => handleChange("materials_shared", e.target.value)}
            />
          </div>
        </div>

        <div className="section-divider">
          <span>Next Steps & Follow-Up</span>
        </div>

        {/* Follow-up Date & Next Action */}
        <div className="form-grid">
          <div className="form-group">
            <label htmlFor="follow_up_date">Follow-up Date</label>
            <input
              id="follow_up_date"
              type="date"
              value={interaction.follow_up_date || ""}
              onChange={(e) => handleChange("follow_up_date", e.target.value)}
            />
          </div>

          <div className="form-group">
            <label htmlFor="next_action">Agreed Next Action</label>
            <textarea
              id="next_action"
              rows={2}
              value={interaction.next_action || ""}
              placeholder="e.g. Send updated pricing proposal before formulary meeting"
              onChange={(e) => handleChange("next_action", e.target.value)}
            />
          </div>
        </div>
      </div>
    </div>
  );
}