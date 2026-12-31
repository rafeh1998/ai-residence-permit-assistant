import { afterEach, describe, expect, it, vi } from "vitest";

import { ApiError, createApiClient } from "./client";

function jsonResponse(body: unknown, status = 200) {
  return new Response(JSON.stringify(body), {
    status,
    headers: { "Content-Type": "application/json" },
  });
}

afterEach(() => {
  vi.unstubAllGlobals();
});

describe("createApiClient", () => {
  it("loads bootstrap data through the generated contract", async () => {
    const fetchMock = vi.fn().mockResolvedValue(
      jsonResponse({
        version: "abc123",
        presets: [{ id: "clean", label: "Clean Student", answers: {} }],
      }),
    );
    vi.stubGlobal("fetch", fetchMock);

    const result = await createApiClient().bootstrap();

    expect(result.version).toBe("abc123");
    expect((fetchMock.mock.calls[0][0] as Request).url).toContain("/api/bootstrap");
  });

  it("maps a typed API error to ApiError field errors", async () => {
    vi.stubGlobal(
      "fetch",
      vi.fn().mockResolvedValue(
        jsonResponse(
          {
            message: "Answer validation failed.",
            field_errors: { full_name: ["Answer is required."] },
          },
          422,
        ),
      ),
    );

    await expect(
      createApiClient().flow({ answers: {}, action: { kind: "open" } }),
    ).rejects.toMatchObject({
      message: "Answer validation failed.",
      status: 422,
      fieldErrors: { full_name: ["Answer is required."] },
    } satisfies Partial<ApiError>);
  });

  it("returns the PDF response as a blob", async () => {
    const fetchMock = vi.fn().mockResolvedValue(
      new Response("pdf-data", {
        status: 200,
        headers: { "Content-Type": "application/pdf" },
      }),
    );
    vi.stubGlobal("fetch", fetchMock);

    const result = await createApiClient().downloadPdf({ full_name: "Ada" });
    const text = await new Promise<string>((resolve, reject) => {
      const reader = new FileReader();
      reader.onload = () => resolve(String(reader.result));
      reader.onerror = () => reject(reader.error);
      reader.readAsText(result);
    });

    expect(text).toBe("pdf-data");
    expect(String(fetchMock.mock.calls[0][0])).toContain("/api/pdf");
  });
});
