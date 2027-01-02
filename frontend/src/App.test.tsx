import { render, screen, waitFor } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { afterEach, describe, expect, it, vi } from "vitest";

import App from "./App";
import type { ApiClient } from "./api/client";
import type { FlowResult, QuestionScreen, SummaryScreen } from "./api/client";

function question(
  id: string,
  text: string,
  type = "text",
  mode: "normal" | "edit" = "normal",
): QuestionScreen {
  return {
    kind: "question",
    question: {
      id,
      text,
      type,
      required: true,
      choices: [],
      min_items: 0,
      max_items: null,
      default: null,
      item_fields: {},
      section: "Personal details",
    },
    mode,
    progress: { answered: 0, number: 1, section: "Personal details" },
    answer: null,
    warnings: [],
  };
}

function summary(items: SummaryScreen["sections"][number]["items"] = []): SummaryScreen {
  return {
    kind: "summary",
    sections: [{ title: "Application details", items }],
    warnings: [
      {
        id: "legacy_review",
        message: "Your case needs advisor review.",
      },
    ],
  };
}

function flowResult(screen: FlowResult["screen"], answers: FlowResult["answers"] = {}): FlowResult {
  return { screen, answers };
}

function fakeApi(overrides: Partial<ApiClient> = {}): ApiClient {
  return {
    bootstrap: vi.fn().mockResolvedValue({ version: "abc123", presets: [] }),
    validateAnswer: vi.fn().mockResolvedValue({ valid: true, errors: [] }),
    flow: vi.fn(),
    downloadPdf: vi.fn().mockResolvedValue(new Blob(["pdf"])),
    ...overrides,
  };
}

afterEach(() => {
  vi.restoreAllMocks();
});

describe("App", () => {
  it("guides a student from start through question screens to the summary", async () => {
    const api = fakeApi({
      flow: vi
        .fn()
        .mockResolvedValueOnce(flowResult(question("family_name", "What is your family name?")))
        .mockResolvedValueOnce(
          flowResult(
            question("study_change_flag", "Did you change your study program?", "boolean"),
            { family_name: "Yilmaz" },
          ),
        )
        .mockResolvedValueOnce(
          flowResult(
            summary([
              { id: "family_name", label: "What is your family name?", value: "Yilmaz" },
              { id: "study_change_flag", label: "Did you change your study program?", value: "Yes" },
            ]),
            { family_name: "Yilmaz", study_change_flag: true },
          ),
        ),
    });

    render(<App api={api} />);
    await userEvent.click(await screen.findByRole("button", { name: "Start" }));

    expect(await screen.findByText("What is your family name?")).toBeInTheDocument();
    expect(screen.getByText("Personal details")).toBeInTheDocument();
    expect(screen.getByText("Question 1")).toBeInTheDocument();
    expect(screen.queryByText(/of \d+/)).not.toBeInTheDocument();
    await userEvent.type(screen.getByLabelText("Your answer"), "Yilmaz");
    await userEvent.click(screen.getByRole("button", { name: "Next" }));

    expect(await screen.findByText("Did you change your study program?")).toBeInTheDocument();
    expect(api.flow).toHaveBeenLastCalledWith({
      answers: {},
      action: { kind: "accept", question_id: "family_name", value: "Yilmaz" },
    });

    await userEvent.click(screen.getByRole("button", { name: "Yes" }));

    expect(await screen.findByText("Your summary")).toBeInTheDocument();
    expect(screen.getByText("Application details")).toBeInTheDocument();
    expect(screen.getByText("Yilmaz")).toBeInTheDocument();
    expect(screen.getByText("Your case needs advisor review.")).toBeInTheDocument();
    expect(screen.getByRole("button", { name: "Download PDF" })).toBeEnabled();
  });

  it("shows validation errors and does not accept an invalid answer", async () => {
    const api = fakeApi({
      validateAnswer: vi.fn().mockResolvedValue({
        valid: false,
        errors: ["Answer is required."],
      }),
      flow: vi.fn().mockResolvedValue(flowResult(question("family_name", "What is your family name?"))),
    });

    render(<App api={api} />);
    await userEvent.click(await screen.findByRole("button", { name: "Start" }));
    await screen.findByText("What is your family name?");
    vi.mocked(api.flow).mockClear();

    await userEvent.click(screen.getByRole("button", { name: "Next" }));

    expect(await screen.findByRole("alert")).toHaveTextContent("Answer is required.");
    expect(api.flow).not.toHaveBeenCalled();
  });

  it("starts a sample shortcut with the answers supplied by the server", async () => {
    const api = fakeApi({
      bootstrap: vi.fn().mockResolvedValue({
        version: "abc123",
        presets: [
          {
            id: "clean",
            label: "Clean Student",
            answers: { family_name: "Yilmaz", blocked_account_ok: true },
          },
        ],
      }),
      flow: vi.fn().mockResolvedValue(
        flowResult(question("study_change_flag", "Did you change your study program?", "boolean"), {
          family_name: "Yilmaz",
          blocked_account_ok: true,
        }),
      ),
    });

    render(<App api={api} />);
    await userEvent.click(await screen.findByRole("button", { name: "Clean Student" }));

    expect(await screen.findByText("Did you change your study program?")).toBeInTheDocument();
    expect(api.flow).toHaveBeenCalledWith({
      answers: { family_name: "Yilmaz", blocked_account_ok: true },
      action: { kind: "open" },
    });
  });

  it("resets the session back to the start screen", async () => {
    const api = fakeApi({
      flow: vi.fn().mockResolvedValue(flowResult(question("family_name", "What is your family name?"))),
    });

    render(<App api={api} />);
    await userEvent.click(await screen.findByRole("button", { name: "Start" }));
    await screen.findByText("What is your family name?");

    await userEvent.click(screen.getByRole("button", { name: "Reset session" }));

    expect(await screen.findByRole("button", { name: "Start" })).toBeInTheDocument();
    expect(screen.queryByText("What is your family name?")).not.toBeInTheDocument();
  });

  it("downloads the generated PDF directly without a server download link", async () => {
    const pdf = new Blob(["pdf-data"], { type: "application/pdf" });
    const api = fakeApi({
      flow: vi.fn().mockResolvedValue(
        flowResult(summary([{ id: "family_name", label: "Family name", value: "Yilmaz" }]), {
          family_name: "Yilmaz",
        }),
      ),
      downloadPdf: vi.fn().mockResolvedValue(pdf),
    });
    vi.spyOn(URL, "createObjectURL").mockReturnValue("blob:test");
    vi.spyOn(URL, "revokeObjectURL").mockImplementation(() => undefined);
    const click = vi
      .spyOn(HTMLAnchorElement.prototype, "click")
      .mockImplementation(() => undefined);

    render(<App api={api} />);
    await userEvent.click(await screen.findByRole("button", { name: "Start" }));
    await screen.findByText("Your summary");
    await userEvent.click(screen.getByRole("button", { name: "Download PDF" }));

    await waitFor(() => {
      expect(api.downloadPdf).toHaveBeenCalledWith({ family_name: "Yilmaz" });
      expect(click).toHaveBeenCalled();
    });
  });
});
