export interface paths {
    "/api/bootstrap": {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        /** Bootstrap */
        get: operations["bootstrap_api_bootstrap_get"];
        put?: never;
        post?: never;
        delete?: never;
        options?: never;
        head?: never;
        patch?: never;
        trace?: never;
    };
    "/api/validate-answer": {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        get?: never;
        put?: never;
        /** Validate One Answer */
        post: operations["validate_one_answer_api_validate_answer_post"];
        delete?: never;
        options?: never;
        head?: never;
        patch?: never;
        trace?: never;
    };
    "/api/flow": {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        get?: never;
        put?: never;
        /** Flow */
        post: operations["flow_api_flow_post"];
        delete?: never;
        options?: never;
        head?: never;
        patch?: never;
        trace?: never;
    };
    "/api/pdf": {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        get?: never;
        put?: never;
        /** Pdf */
        post: operations["pdf_api_pdf_post"];
        delete?: never;
        options?: never;
        head?: never;
        patch?: never;
        trace?: never;
    };
    "/health": {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        /** Health */
        get: operations["health_health_get"];
        put?: never;
        post?: never;
        delete?: never;
        options?: never;
        head?: never;
        patch?: never;
        trace?: never;
    };
}
export type webhooks = Record<string, never>;
export interface components {
    schemas: {
        /** AcceptAction */
        AcceptAction: {
            /**
             * @description discriminator enum property added by openapi-typescript
             * @enum {string}
             */
            kind: "accept";
            /** Question Id */
            question_id: string;
            /** Value */
            value: string | boolean | string[] | {
                [key: string]: unknown;
            }[];
        };
        /** AcceptEditAction */
        AcceptEditAction: {
            /**
             * @description discriminator enum property added by openapi-typescript
             * @enum {string}
             */
            kind: "accept_edit";
            /** Question Id */
            question_id: string;
            /** Value */
            value: string | boolean | string[] | {
                [key: string]: unknown;
            }[];
        };
        /** BackAction */
        BackAction: {
            /**
             * @description discriminator enum property added by openapi-typescript
             * @enum {string}
             */
            kind: "back";
            /** Question Id */
            question_id: string;
        };
        /** BootstrapPreset */
        BootstrapPreset: {
            /** Id */
            id: string;
            /** Label */
            label: string;
            /** Answers */
            answers: {
                [key: string]: string | boolean | string[] | {
                    [key: string]: unknown;
                }[];
            };
        };
        /** BootstrapResponse */
        BootstrapResponse: {
            /** Version */
            version: string;
            /** Presets */
            presets: components["schemas"]["BootstrapPreset"][];
        };
        /** EditAction */
        EditAction: {
            /**
             * @description discriminator enum property added by openapi-typescript
             * @enum {string}
             */
            kind: "edit";
            /** Question Id */
            question_id: string;
        };
        /** ErrorResponse */
        ErrorResponse: {
            /** Message */
            message: string;
            /** Field Errors */
            field_errors?: {
                [key: string]: string[];
            };
        };
        /** FlowRequest */
        FlowRequest: {
            /** Answers */
            answers?: {
                [key: string]: string | boolean | string[] | {
                    [key: string]: unknown;
                }[];
            };
            /** Action */
            action: components["schemas"]["OpenAction"] | components["schemas"]["BackAction"] | components["schemas"]["EditAction"] | components["schemas"]["AcceptAction"] | components["schemas"]["AcceptEditAction"];
        };
        /** FlowResponse */
        FlowResponse: {
            /** Screen */
            screen: components["schemas"]["QuestionScreen"] | components["schemas"]["SummaryScreen"];
            /** Answers */
            answers: {
                [key: string]: string | boolean | string[] | {
                    [key: string]: unknown;
                }[];
            };
        };
        /** HTTPValidationError */
        HTTPValidationError: {
            /** Detail */
            detail?: components["schemas"]["ValidationError"][];
        };
        /** OpenAction */
        OpenAction: {
            /**
             * @description discriminator enum property added by openapi-typescript
             * @enum {string}
             */
            kind: "open";
        };
        /** PdfRequest */
        PdfRequest: {
            /** Answers */
            answers?: {
                [key: string]: string | boolean | string[] | {
                    [key: string]: unknown;
                }[];
            };
        };
        /** ProgressView */
        ProgressView: {
            /** Answered */
            answered: number;
            /** Number */
            number: number;
            /** Section */
            section: string;
        };
        /** QuestionChoice */
        QuestionChoice: {
            /** Value */
            value: string;
            /** Label */
            label: string;
        };
        /** QuestionScreen */
        QuestionScreen: {
            /**
             * @description discriminator enum property added by openapi-typescript
             * @enum {string}
             */
            kind: "question";
            question: components["schemas"]["QuestionView"];
            /**
             * Mode
             * @enum {string}
             */
            mode: "normal" | "edit";
            progress: components["schemas"]["ProgressView"];
            /** Answer */
            answer?: string | boolean | string[] | {
                [key: string]: unknown;
            }[] | null;
            /** Warnings */
            warnings?: components["schemas"]["ReviewWarning"][];
        };
        /** QuestionView */
        QuestionView: {
            /** Id */
            id: string;
            /** Text */
            text: string;
            /** Type */
            type: string;
            /** Required */
            required: boolean;
            /** Choices */
            choices?: components["schemas"]["QuestionChoice"][];
            /**
             * Min Items
             * @default 0
             */
            min_items: number;
            /** Max Items */
            max_items?: number | null;
            /** Default */
            default?: unknown;
            /** Item Fields */
            item_fields?: {
                [key: string]: components["schemas"]["QuestionView"];
            };
            /** Section */
            section: string;
        };
        /** ReviewWarning */
        ReviewWarning: {
            /** Id */
            id: string;
            /** Message */
            message: string;
        };
        /** SummaryItem */
        SummaryItem: {
            /** Id */
            id: string;
            /** Label */
            label: string;
            /** Value */
            value: unknown;
        };
        /** SummaryScreen */
        SummaryScreen: {
            /**
             * @description discriminator enum property added by openapi-typescript
             * @enum {string}
             */
            kind: "summary";
            /** Sections */
            sections: components["schemas"]["SummarySection"][];
            /** Warnings */
            warnings?: components["schemas"]["ReviewWarning"][];
        };
        /** SummarySection */
        SummarySection: {
            /** Title */
            title: string;
            /** Items */
            items: components["schemas"]["SummaryItem"][];
        };
        /** ValidateAnswerRequest */
        ValidateAnswerRequest: {
            /** Question Id */
            question_id: string;
            /** Value */
            value: string | boolean | string[] | {
                [key: string]: unknown;
            }[];
        };
        /** ValidateAnswerResponse */
        ValidateAnswerResponse: {
            /** Valid */
            valid: boolean;
            /** Errors */
            errors: string[];
        };
        /** ValidationError */
        ValidationError: {
            /** Location */
            loc: (string | number)[];
            /** Message */
            msg: string;
            /** Error Type */
            type: string;
            /** Input */
            input?: unknown;
            /** Context */
            ctx?: Record<string, never>;
        };
    };
    responses: never;
    parameters: never;
    requestBodies: never;
    headers: never;
    pathItems: never;
}
export type $defs = Record<string, never>;
export interface operations {
    bootstrap_api_bootstrap_get: {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        requestBody?: never;
        responses: {
            /** @description Successful Response */
            200: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["BootstrapResponse"];
                };
            };
        };
    };
    validate_one_answer_api_validate_answer_post: {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        requestBody: {
            content: {
                "application/json": components["schemas"]["ValidateAnswerRequest"];
            };
        };
        responses: {
            /** @description Successful Response */
            200: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["ValidateAnswerResponse"];
                };
            };
            /** @description Not Found */
            404: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["ErrorResponse"];
                };
            };
            /** @description Validation Error */
            422: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["HTTPValidationError"];
                };
            };
        };
    };
    flow_api_flow_post: {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        requestBody: {
            content: {
                "application/json": components["schemas"]["FlowRequest"];
            };
        };
        responses: {
            /** @description Successful Response */
            200: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["FlowResponse"];
                };
            };
            /** @description Not Found */
            404: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["ErrorResponse"];
                };
            };
            /** @description Unprocessable Entity */
            422: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["ErrorResponse"];
                };
            };
        };
    };
    pdf_api_pdf_post: {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        requestBody: {
            content: {
                "application/json": components["schemas"]["PdfRequest"];
            };
        };
        responses: {
            /** @description Successful Response */
            200: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": unknown;
                    "application/pdf": unknown;
                };
            };
            /** @description Unprocessable Entity */
            422: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["ErrorResponse"];
                };
            };
        };
    };
    health_health_get: {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        requestBody?: never;
        responses: {
            /** @description Successful Response */
            200: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": unknown;
                };
            };
        };
    };
}
