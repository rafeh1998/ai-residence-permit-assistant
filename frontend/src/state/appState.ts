import type { Answers, FlowResult } from "../api/client";
import type { components } from "../api/schema";

export interface AppState {
  presets: components["schemas"]["BootstrapPreset"][];
  screen: FlowResult["screen"] | null;
  answers: Answers;
  error: string;
  busy: boolean;
  downloading: boolean;
}

export type AppAction =
  | { type: "set_presets"; presets: components["schemas"]["BootstrapPreset"][] }
  | { type: "set_error"; message: string }
  | { type: "set_busy"; value: boolean }
  | { type: "set_downloading"; value: boolean }
  | { type: "show_flow"; screen: FlowResult["screen"]; answers: Answers }
  | { type: "reset" };

export const initialAppState: AppState = {
  presets: [],
  screen: null,
  answers: {},
  error: "",
  busy: false,
  downloading: false,
};

export function appReducer(state: AppState, action: AppAction): AppState {
  switch (action.type) {
    case "set_presets":
      return { ...state, presets: action.presets };
    case "set_error":
      return { ...state, error: action.message };
    case "set_busy":
      return { ...state, busy: action.value };
    case "set_downloading":
      return { ...state, downloading: action.value };
    case "show_flow":
      return {
        ...state,
        screen: action.screen,
        answers: action.answers,
        error: "",
      };
    case "reset":
      return {
        ...state,
        screen: null,
        answers: {},
        error: "",
      };
    default:
      return state;
  }
}
