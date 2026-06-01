"use client";

import { useEffect, useState } from "react";
import { useParams, useRouter } from "next/navigation";
import { useAuth } from "@/lib/auth-context";
import { documents as docsApi, workflows as wfApi } from "@/lib/api";
import { Navbar } from "@/components/navbar";
import { StatusBadge } from "@/components/status-badge";
import type { Document, WorkflowRun } from "@/types";

export default function DocumentDetailPage() {
  const { user, loading: authLoading } = useAuth();
  const params = useParams();
  const router = useRouter();
  const docId = params.id as string;

  const [doc, setDoc] = useState<Document | null>(null);
  const [workflows, setWorkflows] = useState<WorkflowRun[]>([]);
  const [error, setError] = useState("");
  const [processing, setProcessing] = useState(false);

  useEffect(() => {
    if (authLoading) return;
    if (!user) { router.replace("/login"); return; }
    loadData();
  }, [user, authLoading, docId, router]);

  async function loadData() {
    try {
      const [d, w] = await Promise.all([
        docsApi.get(docId),
        wfApi.getByDocument(docId),
      ]);
      setDoc(d);
      setWorkflows(w);
    } catch (e: unknown) {
      setError(e instanceof Error ? e.message : "Failed to load document");
    }
  }

  async function handleProcess() {
    setProcessing(true);
    try {
      await docsApi.process(docId);
      await loadData();
    } catch (e: unknown) {
      setError(e instanceof Error ? e.message : "Processing failed");
    } finally {
      setProcessing(false);
    }
  }

  if (authLoading || !user || !doc) return null;

  return (
    <div className="min-h-screen">
      <Navbar />
      <main className="mx-auto max-w-7xl px-4 py-8">
        <button
          onClick={() => router.push("/documents")}
          className="text-sm text-brand-600 hover:underline"
        >
          &larr; Back to Documents
        </button>

        {error && (
          <div className="mt-4 rounded-lg bg-red-50 p-3 text-sm text-red-600">{error}</div>
        )}

        <div className="mt-4 rounded-xl border border-gray-200 bg-white p-6">
          <div className="flex items-start justify-between">
            <div>
              <h1 className="text-2xl font-bold text-gray-900">{doc.title}</h1>
              <div className="mt-2 flex items-center gap-3">
                <StatusBadge value={doc.status} />
                {doc.category && <StatusBadge value={doc.category} />}
                {doc.priority && <StatusBadge value={doc.priority} />}
                {doc.ai_confidence != null && (
                  <span className="text-sm text-gray-500">
                    {(doc.ai_confidence * 100).toFixed(0)}% confidence
                  </span>
                )}
              </div>
            </div>
            {(doc.status === "pending" || doc.status === "failed") && (
              <button
                onClick={handleProcess}
                disabled={processing}
                className="rounded-lg bg-green-600 px-4 py-2 text-sm font-medium text-white hover:bg-green-700 disabled:opacity-50"
              >
                {processing ? "Processing..." : "Process with AI"}
              </button>
            )}
          </div>

          {doc.summary && (
            <div className="mt-6">
              <h2 className="text-sm font-semibold text-gray-700">AI Summary</h2>
              <p className="mt-1 text-sm text-gray-600">{doc.summary}</p>
            </div>
          )}

          <div className="mt-6">
            <h2 className="text-sm font-semibold text-gray-700">Raw Content</h2>
            <pre className="mt-1 max-h-64 overflow-auto rounded-lg bg-gray-50 p-4 text-xs text-gray-700">
              {doc.raw_content}
            </pre>
          </div>

          {doc.extracted_data && Object.keys(doc.extracted_data).length > 0 && (
            <div className="mt-6">
              <h2 className="text-sm font-semibold text-gray-700">Extracted Data</h2>
              <pre className="mt-1 max-h-64 overflow-auto rounded-lg bg-gray-50 p-4 text-xs text-gray-700">
                {JSON.stringify(doc.extracted_data, null, 2)}
              </pre>
            </div>
          )}
        </div>

        {workflows.length > 0 && (
          <div className="mt-6">
            <h2 className="text-lg font-bold text-gray-900">Workflow Runs</h2>
            {workflows.map((wf) => (
              <div key={wf.id} className="mt-4 rounded-xl border border-gray-200 bg-white p-6">
                <div className="flex items-center justify-between">
                  <div className="flex items-center gap-3">
                    <StatusBadge value={wf.status} />
                    <span className="text-sm text-gray-500">
                      {new Date(wf.started_at).toLocaleString()}
                    </span>
                  </div>
                  {wf.result_summary && (
                    <span className="text-sm text-gray-600">{wf.result_summary}</span>
                  )}
                </div>

                <div className="mt-4">
                  <h3 className="text-sm font-semibold text-gray-700">Pipeline Steps</h3>
                  <div className="mt-2 space-y-2">
                    {wf.steps.map((step) => (
                      <div
                        key={step.id}
                        className="flex items-center justify-between rounded-lg bg-gray-50 px-4 py-2"
                      >
                        <div className="flex items-center gap-3">
                          <StatusBadge value={step.status} />
                          <span className="text-sm font-medium capitalize text-gray-700">
                            {step.step_name}
                          </span>
                          <span className="text-xs text-gray-400">({step.agent_name})</span>
                        </div>
                        {step.duration_ms != null && (
                          <span className="text-xs text-gray-500">{step.duration_ms}ms</span>
                        )}
                      </div>
                    ))}
                  </div>
                </div>
              </div>
            ))}
          </div>
        )}
      </main>
    </div>
  );
}
