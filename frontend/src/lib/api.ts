
export type PolicySource = {
    source_id: string;
    filename: string;
    page_number: number;
};

export type ChatResponse = {
    answer: string;
    sources: PolicySource[];
};

export type PolicyDocument = {
    id: string;
    filename: string;
    status: string;
    uploaded_at: string | null;
};

const API_BASE_URL =
    process.env.NEXT_PUBLIC_API_URL || "http://127.0.0.1:8000";

// Retrieve available policy documents from FastAPI.
export async function getPolicyDocuments(): Promise<PolicyDocument[]> {
    const response = await fetch(`${API_BASE_URL}/api/v1/documents`);

    if (!response.ok) {
        throw new Error(
            `Unable to load policy documents (${response.status}).`
        );
    }

    return response.json();
}

// Send a policy question to FastAPI.
export async function askPolicyQuestion(
    question: string,
    sourceFilename: string
): Promise<ChatResponse> {
    const response = await fetch(`${API_BASE_URL}/api/v1/chat`, {
        method: "POST",
        headers: {
            "Content-Type": "application/json",
        },
        body: JSON.stringify({
            question,
            source_filename: sourceFilename,
        }),
    });

    if (!response.ok) {
        const errorText = await response.text();

        throw new Error(
            `API request failed (${response.status}): ${errorText}`
        );
    }

    return response.json();
}
