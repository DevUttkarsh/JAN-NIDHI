"use client";

import { useState } from "react";
import { Bot, ExternalLink, Mic, Send, Volume2 } from "lucide-react";
import { apiFetch } from "@/lib/api";
import { PageHeader } from "@/components/layout/PageHeader";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card, CardContent } from "@/components/ui/card";
import { Input } from "@/components/ui/input";

interface AssistantMsg {
  role: "user" | "assistant";
  content: string;
  provider?: string;
  citations?: Array<{
    title: string;
    source_name?: string | null;
    source_url?: string | null;
    record_type: string;
  }>;
}

const SAMPLE_QUESTIONS_EN = [
  "How much funding was released for projects in Odisha?",
  "Which States are integrated into JAN NIDHI?",
  "Why is information unavailable for Tamil Nadu?",
  "Compare expenditure between financial years.",
  "Show details for JN-OD-2025-001 and its contractor.",
];

const SAMPLE_QUESTIONS_HI = [
  "Odisha में परियोजनाओं के लिए कितनी राशि जारी हुई?",
  "JAN NIDHI में कौन-कौन से राज्य एकीकृत हैं?",
  "JN-OD-2025-001 परियोजना और ठेकेदार का विवरण दिखाएँ।",
];

export default function AssistantPage() {
  const [language, setLanguage] = useState<"en" | "hi">("en");
  const [input, setInput] = useState("");
  const [loading, setLoading] = useState(false);
  const [conversationId, setConversationId] = useState<string | null>(null);
  const [messages, setMessages] = useState<AssistantMsg[]>([
    {
      role: "assistant",
      content:
        "Welcome to JAN NIDHI AI – Government Transparency Assistant. Ask about government funds, expenditure, schemes, departments, contractors, projects, or official physical progress in English or Hindi.",
    },
  ]);

  async function ask(question?: string) {
    const q = (question ?? input).trim();
    if (!q || loading) return;
    setInput("");
    setMessages((prev) => [...prev, { role: "user", content: q }]);
    setLoading(true);
    try {
      const res = await apiFetch<{
        conversation_id: string;
        answer: string;
        provider_used: string;
        citations: Array<{
          title: string;
          source_name?: string | null;
          source_url?: string | null;
          record_type: string;
        }>;
      }>("/chatbot/query", {
        method: "POST",
        body: JSON.stringify({ message: q, language, conversation_id: conversationId }),
      });
      setConversationId(res.conversation_id);
      setMessages((prev) => [
        ...prev,
        {
          role: "assistant",
          content: res.answer,
          provider: res.provider_used,
          citations: res.citations,
        },
      ]);
    } catch (err) {
      setMessages((prev) => [
        ...prev,
        {
          role: "assistant",
          content: err instanceof Error ? err.message : "Failed to query assistant.",
        },
      ]);
    } finally {
      setLoading(false);
    }
  }

  function startMic() {
    if (typeof window === "undefined") return;
    const SpeechRecognition =
      (
        window as unknown as {
          SpeechRecognition?: new () => any;
          webkitSpeechRecognition?: new () => any;
        }
      ).SpeechRecognition ||
      (window as unknown as { webkitSpeechRecognition?: new () => any }).webkitSpeechRecognition;
    if (!SpeechRecognition) return;
    const rec = new SpeechRecognition();
    rec.lang = language === "hi" ? "hi-IN" : "en-IN";
    rec.onresult = (event: any) => {
      const t = event.results?.[0]?.[0]?.transcript;
      if (t) setInput(t);
    };
    rec.start();
  }

  function speak(text: string) {
    if (typeof window === "undefined" || !("speechSynthesis" in window)) return;
    window.speechSynthesis.cancel();
    const u = new SpeechSynthesisUtterance(text);
    u.lang = language === "hi" ? "hi-IN" : "en-IN";
    window.speechSynthesis.speak(u);
  }

  const prompts = language === "hi" ? SAMPLE_QUESTIONS_HI : SAMPLE_QUESTIONS_EN;

  return (
    <div>
      <PageHeader
        badge="JAN NIDHI AI"
        title="JAN NIDHI AI – Government Transparency Assistant"
        subtitle="Answers grounded in JAN NIDHI SQL financial records and indexed official government documents (English & हिंदी)."
        actions={
          <div className="flex gap-2">
            <Button
              variant={language === "en" ? "primary" : "outline"}
              size="sm"
              onClick={() => setLanguage("en")}
            >
              English
            </Button>
            <Button
              variant={language === "hi" ? "primary" : "outline"}
              size="sm"
              onClick={() => setLanguage("hi")}
            >
              हिंदी (Hindi)
            </Button>
          </div>
        }
      />

      <div className="mx-auto grid max-w-7xl gap-6 px-4 py-8 lg:grid-cols-12">
        <div className="space-y-3 lg:col-span-4">
          <Card>
            <CardContent className="space-y-2 pt-5">
              <div className="text-xs font-semibold uppercase tracking-wide text-slate-500">
                Suggested Civic Questions
              </div>
              {prompts.map((q) => (
                <button
                  key={q}
                  type="button"
                  onClick={() => ask(q)}
                  className="block w-full rounded-lg border border-slate-200 p-2.5 text-left text-xs text-slate-700 hover:bg-slate-50"
                >
                  {q}
                </button>
              ))}
            </CardContent>
          </Card>
        </div>

        <Card className="flex h-[580px] flex-col lg:col-span-8">
          <div className="flex-1 space-y-4 overflow-y-auto p-5">
            {messages.map((m, i) => (
              <div
                key={i}
                className={
                  m.role === "user"
                    ? "ml-12 rounded-xl bg-navy-800 p-3.5 text-sm text-white"
                    : "mr-6 rounded-xl border border-slate-200 bg-slate-50 p-3.5 text-sm text-slate-800"
                }
              >
                <div className="mb-1 flex items-center justify-between text-xs opacity-75">
                  <span className="inline-flex items-center gap-1 font-semibold">
                    {m.role === "assistant" && <Bot className="h-3.5 w-3.5 text-amber-600" />}
                    {m.role === "user" ? "Citizen" : "JAN NIDHI AI"}
                  </span>
                  {m.provider && <Badge variant="muted">{m.provider}</Badge>}
                </div>
                <div className="whitespace-pre-wrap leading-relaxed">{m.content}</div>
                {m.role === "assistant" && (
                  <div className="mt-2 space-y-1 border-t border-slate-200 pt-2">
                    <div className="flex items-center justify-between">
                      <span className="text-[11px] font-medium text-slate-500">
                        Original Source Citations
                      </span>
                      <button
                        type="button"
                        onClick={() => speak(m.content)}
                        className="inline-flex items-center gap-1 text-[11px] text-navy-700 hover:underline"
                      >
                        <Volume2 className="h-3.5 w-3.5" /> Listen
                      </button>
                    </div>
                    {(m.citations || []).map((c, idx) => (
                      <div
                        key={idx}
                        className="flex items-center justify-between text-[11px] text-slate-600"
                      >
                        <span>
                          {c.title} ({c.record_type})
                        </span>
                        {c.source_url && (
                          <a
                            href={c.source_url}
                            target="_blank"
                            rel="noreferrer"
                            className="inline-flex items-center gap-1 text-navy-700 hover:underline"
                          >
                            Source <ExternalLink className="h-3 w-3" />
                          </a>
                        )}
                      </div>
                    ))}
                  </div>
                )}
              </div>
            ))}
            {loading && (
              <div className="text-xs text-slate-500">
                Retrieving SQL metrics &amp; documents...
              </div>
            )}
          </div>

          <form
            onSubmit={(e) => {
              e.preventDefault();
              ask();
            }}
            className="flex gap-2 border-t border-slate-200 p-4"
          >
            <Button type="button" variant="outline" onClick={startMic} title="Speech-to-text">
              <Mic className="h-4 w-4" />
            </Button>
            <Input
              value={input}
              onChange={(e) => setInput(e.target.value)}
              placeholder={
                language === "hi"
                  ? "सरकारी निधि या परियोजना के बारे में पूछें..."
                  : "Ask about government funds, projects, contractors..."
              }
            />
            <Button type="submit" disabled={loading}>
              <Send className="h-4 w-4" /> Ask
            </Button>
          </form>
        </Card>
      </div>
    </div>
  );
}
