import createClient from "openapi-fetch";

import type { components, paths } from "./schema";

type Schemas = components["schemas"];

export type Answers = Record<string, Schemas["FlowResponse"]["answers"][string]>;
export type FlowAction = Schemas["FlowRequest"]["action"];
export type QuestionScreen = Schemas["QuestionScreen"];
export type SummaryScreen = Schemas["SummaryScreen"];
export type FlowResult = Schemas["FlowResponse"];
export type ReviewWarning = Schemas["ReviewWarning"];

export class ApiError extends Error {
  readonly status: number;
  readonly fieldErrors: Record<string, string[]>;

  constructor(
    message: string,
    status: number,
    fieldErrors: Record<string, string[]> = {},
  ) {
    super(message);
    this.name = "ApiError";
    this.status = status;
    this.fieldErrors = fieldErrors;
  }
}

export interface ApiClient {
  bootstrap(): Promise<Schemas["BootstrapResponse"]>;
  validateAnswer(
    questionId: string,
    value: Answers[string],
  ): Promise<Schemas["ValidateAnswerResponse"]>;
  flow(request: Schemas["FlowRequest"]): Promise<FlowResult>;
  downloadPdf(answers: Answers): Promise<Blob>;
}

function errorFromPayload(
  payload: Schemas["ErrorResponse"] | undefined,
  status: number,
): ApiError {
  return new ApiError(
    payload?.message || `Request failed with status ${status}`,
    status,
    payload?.field_errors || {},
  );
}

function unwrap<T>(result: {
  data?: T;
  error?: unknown;
  response: Response;
}): T {
  if (!result.response.ok || result.error) {
    throw errorFromPayload(
      result.error as Schemas["ErrorResponse"] | undefined,
      result.response.status,
    );
  }
  if (result.data === undefined) {
    throw new ApiError("The service returned an empty response.", result.response.status);
  }
  return result.data;
}

export function createApiClient(baseUrl = ""): ApiClient {
  const resolvedBaseUrl = baseUrl || window.location.origin;
  const client = createClient<paths>({ baseUrl: resolvedBaseUrl });

  return {
    async bootstrap() {
      return unwrap(await client.GET("/api/bootstrap"));
    },

    async validateAnswer(questionId, value) {
      return unwrap(
        await client.POST("/api/validate-answer", {
          body: { question_id: questionId, value },
        }),
      );
    },

    async flow(request) {
      return unwrap(await client.POST("/api/flow", { body: request }));
    },

    async downloadPdf(answers) {
      const response = await fetch(`${resolvedBaseUrl}/api/pdf`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ answers }),
      });

      if (!response.ok) {
        let payload: Schemas["ErrorResponse"] | undefined;
        try {
          payload = (await response.json()) as Schemas["ErrorResponse"];
        } catch {
          payload = undefined;
        }
        throw errorFromPayload(payload, response.status);
      }

      return response.blob();
    },
  };
}
