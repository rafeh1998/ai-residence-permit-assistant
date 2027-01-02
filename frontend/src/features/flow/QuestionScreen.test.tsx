import { render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { describe, expect, it, vi } from "vitest";

import type { QuestionScreen } from "../../api/client";
import type { components } from "../../api/schema";
import { QuestionScreen as QuestionScreenView } from "./QuestionScreen";

type QuestionView = components["schemas"]["QuestionView"];

function view(overrides: Partial<QuestionView>): QuestionView {
  return {
    id: "question",
    text: "Question",
    type: "text",
    required: true,
    choices: [],
    min_items: 0,
    max_items: null,
    default: null,
    item_fields: {},
    section: "Personal details",
    ...overrides,
  };
}

function screenFor(question: QuestionView): QuestionScreen {
  return {
    kind: "question",
    question,
    mode: "normal",
    progress: { answered: 0, number: 1, section: question.section },
    answer: null,
    warnings: [],
  };
}

function renderQuestion(question: QuestionView) {
  const onSubmit = vi.fn();
  render(
    <QuestionScreenView
      screen={screenFor(question)}
      error=""
      busy={false}
      onSubmit={onSubmit}
    />,
  );
  return onSubmit;
}

describe("QuestionScreen", () => {
  it("shows the section title above a text question with a typing box", () => {
    renderQuestion(view({ type: "text", text: "What is your family name?" }));

    expect(screen.getByText("Personal details")).toBeInTheDocument();
    expect(screen.getByLabelText("Your answer")).toHaveAttribute("type", "text");
  });

  it("uses a date picker for dates", () => {
    renderQuestion(view({ type: "date", text: "What is your date of birth?" }));

    expect(screen.getByLabelText("Your answer")).toHaveAttribute("type", "date");
  });

  it("uses Yes and No buttons for yes/no questions", async () => {
    const onSubmit = renderQuestion(
      view({ type: "boolean", text: "Did you change your study program?" }),
    );

    await userEvent.click(screen.getByRole("button", { name: "No" }));

    expect(onSubmit).toHaveBeenCalledWith(false);
  });

  it("uses radio buttons for a single choice with up to four options", async () => {
    const onSubmit = renderQuestion(
      view({
        type: "choice",
        text: "What is your gender?",
        choices: [
          { value: "maennlich", label: "Male" },
          { value: "weiblich", label: "Female" },
        ],
      }),
    );

    expect(screen.getByRole("radio", { name: "Male" })).toBeInTheDocument();
    await userEvent.click(screen.getByRole("radio", { name: "Female" }));
    await userEvent.click(screen.getByRole("button", { name: "Next" }));

    expect(onSubmit).toHaveBeenCalledWith("weiblich");
  });

  it("uses a dropdown for a single choice with five or more options", async () => {
    const onSubmit = renderQuestion(
      view({
        type: "choice",
        text: "What is your marital status?",
        choices: [
          { value: "ledig", label: "Single" },
          { value: "verheiratet", label: "Married" },
          { value: "getrennt_lebend", label: "Separated" },
          { value: "geschieden", label: "Divorced" },
          { value: "verwitwet", label: "Widowed" },
        ],
      }),
    );

    expect(screen.queryByRole("radio")).not.toBeInTheDocument();
    await userEvent.selectOptions(screen.getByLabelText("Choose an option"), "verheiratet");
    await userEvent.click(screen.getByRole("button", { name: "Next" }));

    expect(onSubmit).toHaveBeenCalledWith("verheiratet");
  });

  it("uses checkboxes for multiple choice questions", async () => {
    const onSubmit = renderQuestion(
      view({
        type: "multichoice",
        text: "What required documents do you already have?",
        choices: [
          { value: "passport", label: "Valid passport" },
          { value: "rental_contract", label: "Rental contract" },
        ],
      }),
    );

    await userEvent.click(screen.getByRole("checkbox", { name: "Valid passport" }));
    await userEvent.click(screen.getByRole("checkbox", { name: "Rental contract" }));
    await userEvent.click(screen.getByRole("button", { name: "Next" }));

    expect(onSubmit).toHaveBeenCalledWith(["passport", "rental_contract"]);
  });

  it("adds and removes repeated text entries within the allowed bounds", async () => {
    const onSubmit = renderQuestion(
      view({
        type: "text_list",
        text: "What study programs are you enrolled in or applying for?",
        min_items: 1,
        max_items: 2,
      }),
    );

    expect(screen.getByRole("button", { name: "Remove entry 1" })).toBeDisabled();
    await userEvent.click(screen.getByRole("button", { name: "Add entry" }));
    expect(screen.getByRole("button", { name: "Add entry" })).toBeDisabled();

    await userEvent.type(screen.getByLabelText("Entry 1"), "Computer Science");
    await userEvent.type(screen.getByLabelText("Entry 2"), "Mathematics");
    await userEvent.click(screen.getByRole("button", { name: "Remove entry 2" }));
    await userEvent.click(screen.getByRole("button", { name: "Next" }));

    expect(onSubmit).toHaveBeenCalledWith(["Computer Science"]);
  });

  it("renders the right detail controls inside repeated entries", async () => {
    const onSubmit = renderQuestion(
      view({
        type: "record_list",
        text: "List your children.",
        max_items: 2,
        item_fields: {
          family_name: view({ id: "family_name", text: "Family name", required: false }),
          birth_date: view({ id: "birth_date", text: "Date of birth", type: "date", required: false }),
          gender: view({
            id: "gender",
            text: "Gender",
            type: "choice",
            required: false,
            choices: [
              { value: "maennlich", label: "Male" },
              { value: "weiblich", label: "Female" },
            ],
          }),
        },
      }),
    );

    await userEvent.click(screen.getByRole("button", { name: "Add entry" }));
    await userEvent.type(screen.getByLabelText("Entry 1 Family name"), "Yilmaz");
    expect(screen.getByLabelText("Entry 1 Date of birth")).toHaveAttribute("type", "date");
    await userEvent.click(screen.getByRole("radio", { name: "Entry 1 Female" }));
    await userEvent.click(screen.getByRole("button", { name: "Next" }));

    expect(onSubmit).toHaveBeenCalledWith([
      { family_name: "Yilmaz", gender: "weiblich" },
    ]);
  });
});
