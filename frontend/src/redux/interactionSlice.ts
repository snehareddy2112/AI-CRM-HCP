import { createSlice, type PayloadAction } from "@reduxjs/toolkit";
import type { Interaction } from "../types/interaction";

const initialState: Interaction = {
  hcp_name: "",
  interaction_date: "",
  interaction_type: "Meeting",
  summary: "",
  sentiment: "Neutral",
  products_discussed: "",
  materials_shared: "",
  follow_up_date: "",
  next_action: "",
};

const interactionSlice = createSlice({
  name: "interaction",
  initialState,
  reducers: {
    setInteraction: (_, action: PayloadAction<Interaction>) => {
      return {
        ...initialState,
        ...action.payload,
      };
    },

    updateField: (
      state,
      action: PayloadAction<{ field: keyof Interaction; value: string | number | undefined }>
    ) => {
      // eslint-disable-next-line @typescript-eslint/no-explicit-any
      (state as any)[action.payload.field] = action.payload.value;
    },

    clearInteraction: () => initialState,
  },
});

export const { setInteraction, updateField, clearInteraction } =
  interactionSlice.actions;

export default interactionSlice.reducer;