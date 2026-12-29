
"use client";

import { useEffect, useState, type FormEvent } from "react";
import {
    askPolicyQuestion,
    getPolicyDocuments,
    type PolicyDocument,
} from "@/lib/api";

type Source = {
    source_id: string;
    filename: string;
    page_number: number;
};

type Message = {
    id: number;
    role: "user" | "assistant";
    content: string;
    sources?: Source[];
};

const suggestions = [
    "How many days of earned leave can I carry forward?",
    "What are the restricted holidays?",
    "What employee benefits are available?",
];

export default function PolicyCopilot() {
    const [documents, setDocuments] = useState<PolicyDocument[]>([]);
    const [selectedDocument, setSelectedDocument] = useState("");

    const [documentsLoading, setDocumentsLoading] = useState(true);
    const [documentsError, setDocumentsError] = useState("");

    const [question, setQuestion] = useState("");
    const [messages, setMessages] = useState<Message[]>([]);
    const [loading, setLoading] = useState(false);
    const [expandedSource, setExpandedSource] = useState<number | null>(
        null
    );

    // Load policy documents from the backend when the component mounts.
    useEffect(() => {
        let active = true;

        async function loadDocuments() {
            try {
                setDocumentsLoading(true);
                setDocumentsError("");

                const result = await getPolicyDocuments();

                if (!active) return;

                setDocuments(result);

                const processedDocuments = result.filter(
                    (document) =>
                        document.status.toLowerCase() === "processed"
                );

                const preferredDocument = processedDocuments.find(
                    (document) => document.filename === "HR_Handbook.pdf"
                );

                if (preferredDocument) {
                    setSelectedDocument(preferredDocument.filename);
                } else if (processedDocuments.length > 0) {
                    setSelectedDocument(processedDocuments[0].filename);
                } else {
                    setSelectedDocument("");
                }
            } catch (error) {
                if (!active) return;

                console.error("Document loading error:", error);

                setDocumentsError(
                    error instanceof Error
                        ? error.message
                        : "Unable to load policy documents."
                );
            } finally {
                if (active) {
                    setDocumentsLoading(false);
                }
            }
        }

        void loadDocuments();

        return () => {
            active = false;
        };
    }, []);

    // Only documents that have completed processing can be used for chat.
    const availableDocuments = documents.filter(
        (document) =>
            document.status.toLowerCase() === "processed"
    );

    // Handle document selection.
    function handleDocumentChange(filename: string) {
        if (filename === selectedDocument) return;

        setSelectedDocument(filename);

        // Avoid mixing answers from different policy documents.
        setMessages([]);
        setQuestion("");
        setExpandedSource(null);
    }

    // Send a question to the actual FastAPI backend.
    async function sendQuestion(text: string) {
        const trimmedQuestion = text.trim();

        if (!trimmedQuestion || loading || !selectedDocument) {
            return;
        }

        const userMessage: Message = {
            id: Date.now(),
            role: "user",
            content: trimmedQuestion,
        };

        setMessages((previous) => [...previous, userMessage]);
        setQuestion("");
        setLoading(true);

        try {
            const result = await askPolicyQuestion(
                trimmedQuestion,
                selectedDocument
            );

            const assistantMessage: Message = {
                id: Date.now() + 1,
                role: "assistant",
                content: result.answer,
                sources: result.sources,
            };

            setMessages((previous) => [
                ...previous,
                assistantMessage,
            ]);
        } catch (error) {
            console.error("Policy API error:", error);

            const errorMessage: Message = {
                id: Date.now() + 1,
                role: "assistant",
                content:
                    error instanceof Error
                        ? error.message
                        : "Something went wrong while contacting the policy service.",
                sources: [],
            };

            setMessages((previous) => [
                ...previous,
                errorMessage,
            ]);
        } finally {
            setLoading(false);
        }
    }

    // Handle chat form submission.
    function submitQuestion(event: FormEvent<HTMLFormElement>) {
        event.preventDefault();
        void sendQuestion(question);
    }

    // Handle suggested questions.
    function askSuggestion(suggestion: string) {
        void sendQuestion(suggestion);
    }

    // Start a new conversation.
    function startNewChat() {
        setMessages([]);
        setQuestion("");
        setExpandedSource(null);
    }

    return (
        <main className="app-shell">
            {/* Sidebar */}
            <aside className="sidebar">
                <div className="brand">
                    <div className="brand-icon">✦</div>

                    <div>
                        <h1>Policy Copilot</h1>
                        <p>AI-powered policy assistant</p>
                    </div>
                </div>

                <button
                    className="new-chat-button"
                    onClick={startNewChat}
                >
                    <span>＋</span>
                    New conversation
                </button>

                <div className="sidebar-section">
                    <p className="sidebar-label">WORKSPACE</p>

                    <div className="sidebar-item active">
                        <span>▤</span>
                        Policy assistant
                    </div>

                    <div className="sidebar-item">
                        <span>◷</span>
                        Recent conversations
                    </div>
                </div>

                {/* Dynamic policy documents */}
                <div className="sidebar-section">
                    <p className="sidebar-label">POLICY DOCUMENTS</p>

                    {documentsLoading && (
                        <p className="document-loading">
                            Loading documents...
                        </p>
                    )}

                    {documentsError && (
                        <p className="document-error">
                            {documentsError}
                        </p>
                    )}

                    {!documentsLoading &&
                        !documentsError &&
                        availableDocuments.length === 0 && (
                            <p className="document-loading">
                                No processed documents available.
                            </p>
                        )}

                    {availableDocuments.map((document) => (
                        <button
                            key={document.id}
                            className={`document-link ${selectedDocument === document.filename
                                    ? "selected"
                                    : ""
                                }`}
                            onClick={() =>
                                handleDocumentChange(document.filename)
                            }
                            disabled={loading}
                            title={document.filename}
                        >
                            <span>▧</span>
                            <span>{document.filename}</span>
                        </button>
                    ))}
                </div>

                <div className="sidebar-bottom">
                    <div className="profile-avatar">P</div>

                    <div>
                        <strong>Policy User</strong>
                        <p>Employee workspace</p>
                    </div>
                </div>
            </aside>

            {/* Main application panel */}
            <section className="main-panel">
                {/* Header */}
                <header className="topbar">
                    <div>
                        <h2>Policy Assistant</h2>
                        <p>Ask questions about your policy documents</p>
                    </div>

                    <span className="demo-badge">API CONNECTED</span>
                </header>

                {/* Selected document */}
                <div className="document-toolbar">
                    <div>
                        <span className="toolbar-label">
                            CURRENT DOCUMENT
                        </span>

                        <strong>
                            {selectedDocument || "No document selected"}
                        </strong>
                    </div>

                    <span className="document-status">
                        <span className="status-dot" />
                        {selectedDocument ? "Selected" : "Unavailable"}
                    </span>
                </div>

                {/* Chat area */}
                <div className="chat-area">
                    {messages.length === 0 ? (
                        <div className="welcome-screen">
                            <div className="welcome-icon">✦</div>

                            <h2>How can I help you today?</h2>

                            <p>
                                Ask a question about your selected policy document.
                                Answers will include references to their source pages.
                            </p>

                            <div className="suggestion-grid">
                                {suggestions.map((suggestion) => (
                                    <button
                                        key={suggestion}
                                        className="suggestion-card"
                                        onClick={() => askSuggestion(suggestion)}
                                        disabled={loading || !selectedDocument}
                                    >
                                        <span>↗</span>
                                        {suggestion}
                                    </button>
                                ))}
                            </div>
                        </div>
                    ) : (
                        <div className="conversation">
                            {messages.map((message) => (
                                <div
                                    key={message.id}
                                    className={`message-row ${message.role}`}
                                >
                                    <div className="message-avatar">
                                        {message.role === "user" ? "P" : "✦"}
                                    </div>

                                    <div className="message-content">
                                        <span className="message-role">
                                            {message.role === "user"
                                                ? "You"
                                                : "Policy Copilot"}
                                        </span>

                                        <p>{message.content}</p>

                                        {/* Source citations */}
                                        {message.sources &&
                                            message.sources.length > 0 && (
                                                <div className="sources-section">
                                                    <span className="sources-heading">
                                                        Sources
                                                    </span>

                                                    {message.sources.map((source) => (
                                                        <div
                                                            key={`${message.id}-${source.source_id}`}
                                                            className="source-card"
                                                        >
                                                            <button
                                                                className="source-toggle"
                                                                onClick={() =>
                                                                    setExpandedSource(
                                                                        expandedSource === message.id
                                                                            ? null
                                                                            : message.id
                                                                    )
                                                                }
                                                            >
                                                                <span>▧</span>

                                                                <span>
                                                                    {source.filename} · Page{" "}
                                                                    {source.page_number}
                                                                </span>

                                                                <span>
                                                                    {expandedSource === message.id
                                                                        ? "−"
                                                                        : "+"}
                                                                </span>
                                                            </button>

                                                            {expandedSource === message.id && (
                                                                <p className="source-detail">
                                                                    Source ID: {source.source_id}
                                                                    <br />
                                                                    Document: {source.filename}
                                                                    <br />
                                                                    Page: {source.page_number}
                                                                </p>
                                                            )}
                                                        </div>
                                                    ))}
                                                </div>
                                            )}
                                    </div>
                                </div>
                            ))}

                            {/* Loading indicator */}
                            {loading && (
                                <div className="message-row assistant">
                                    <div className="message-avatar">✦</div>

                                    <div className="message-content">
                                        <span className="message-role">
                                            Policy Copilot
                                        </span>

                                        <p>Searching policy documents...</p>
                                    </div>
                                </div>
                            )}
                        </div>
                    )}
                </div>

                {/* Chat input */}
                <footer className="chat-footer">
                    <form
                        className="chat-input-container"
                        onSubmit={submitQuestion}
                    >
                        <input
                            type="text"
                            value={question}
                            onChange={(event) =>
                                setQuestion(event.target.value)
                            }
                            placeholder="Ask anything about your policy..."
                            disabled={loading || !selectedDocument}
                        />

                        <button
                            type="submit"
                            disabled={
                                !question.trim() ||
                                loading ||
                                !selectedDocument
                            }
                        >
                            ↑
                        </button>
                    </form>

                    <p className="footer-note">
                        AI-generated responses should be verified against the
                        cited policy document.
                    </p>
                </footer>
            </section>
        </main>
    );
}
