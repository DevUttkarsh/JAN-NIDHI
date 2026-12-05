"use client";

import { useState } from "react";
import Link from "next/link";
import { Bot, Maximize2, Mic, Send, Volume2, X } from "lucide-react";
import { apiFetch } from "@/lib/api";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";

interface ChatMsg {
  role: "user" | "assistant";
  content: string;
  citations?: Array<{ title: string; source_url?: string | null; source_name?: string | null }>;
}

export function FloatingAssistant() {
  const [open, setOpen] = useState(false);
  const [language, setLanguage] = useState<"en" | "hi">("en");
  const [input, setInput] = useState("");
  const [loading, setLoading] = useState(false);
  const [conversationId, setConversationId] = useState<string | null>(null);
  const [messages, setMessages] = useState<ChatMsg[]>([
    {
      role: "assistant",
      content:
        "Namaste! I am JAN NIDHI AI – Government Transparency Assistant. Ask about fund releases, state integration status, projects, schemes, contractors, or physical progress in English or हिंदी.",
    },
  ]);

  async function sendMessage(text?: string) {
    const query = (text ?? input).trim();
    if (!query || loading) return;
    setInput("");
    setMessages((prev) => [...prev, { role: "user", content: query }]);
    setLoading(true);
    try {
      const res = await apiFetch<{
        conversation_id: string;
        answer: string;
        citations: Array<{
          title: string;
          source_url?: string | null;
          source_name?: string | null;
        }>;
      }>("/chatbot/query", {
        method: "POST",
        body: JSON.stringify({
          message: query,
          language,
          conversation_id: conversationId,
        }),
      });
      setConversationId(res.conversation_id);
      setMessages((prev) => [
        ...prev,
        { role: "assistant", content: res.answer, citations: res.citations },
      ]);
    } catch (err) {
      setMessages((prev) => [
        ...prev,
        {
          role: "assistant",
          content:
            err instanceof Error
              ? `Unable to query JAN NIDHI AI: ${err.message}`
              : "Unable to query JAN NIDHI AI.",
        },
      ]);
    } finally {
      setLoading(false);
    }
  }

  function startVoiceInput() {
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
      const transcript = event.results?.[0]?.[0]?.transcript;
      if (transcript) setInput(transcript);
    };
    rec.start();
  }

  function speakText(text: string) {
    if (typeof window === "undefined" || !("speechSynthesis" in window)) return;
    window.speechSynthesis.cancel();
    const utter = new SpeechSynthesisUtterance(text);
    utter.lang = language === "hi" ? "hi-IN" : "en-IN";
    window.speechSynthesis.speak(utter);
  }

  return (
    <div className="fixed bottom-5 right-5 z-50">
      {!open ? (
        <button
          type="button"
          onClick={() => setOpen(true)}
          aria-label="Open JAN NIDHI AI Assistant"
          className="flex items-center gap-2 rounded-full bg-navy-800 px-4 py-3 text-sm font-semibold text-white shadow-xl ring-2 ring-amber-400/60 transition hover:bg-navy-700"
        >
          <Bot className="h-5 w-5 text-amber-300" />
          <span>JAN NIDHI AI</span>
        </button>
      ) : (
        <div className="flex h-[500px] w-[360px] max-w-[calc(100vw-2rem)] flex-col overflow-hidden rounded-2xl border border-slate-200 bg-white shadow-2xl">
          <div className="flex items-center justify-between bg-navy-900 px-4 py-3 text-white">
            <div className="flex items-center gap-2">
              <Bot className="h-5 w-5 text-amber-300" />
              <div>
                <div className="text-xs font-bold">JAN NIDHI AI</div>
                <div className="text-[10px] text-slate-300">Government Transparency Assistant</div>
              </div>
            </div>
            <div className="flex items-center gap-1.5">
              <button
                type="button"
                onClick={() => setLanguage((l) => (l === "en" ? "hi" : "en"))}
                className="rounded bg-navy-700 px-2 py-0.5 text-[11px] font-medium text-amber-200"
              >
                {language === "en" ? "EN" : "हिंदी"}
              </button>
              <Link
                href="/assistant"
                className="rounded p-1 text-slate-300 hover:text-white"
                title="Full View"
              >
                <Maximize2 className="h-4 w-4" />
              </Link>
              <button
                type="button"
                onClick={() => setOpen(false)}
                className="rounded p-1 text-slate-300 hover:text-white"
                aria-label="Close assistant"
              >
                <X className="h-4 w-4" />
              </button>
            </div>
          </div>

          <div className="flex-1 space-y-3 overflow-y-auto p-3 text-xs">
            {messages.map((m, idx) => (
              <div
                key={idx}
                className={
                  m.role === "user"
                    ? "ml-8 rounded-xl bg-navy-800 p-2.5 text-white"
                    : "mr-4 rounded-xl border border-slate-200 bg-slate-50 p-2.5 text-slate-800"
                }
              >
                <div className="whitespace-pre-wrap leading-relaxed">{m.content}</div>
                {m.role === "assistant" && (
                  <div className="mt-1.5 flex items-center justify-between gap-2 border-t border-slate-200/70 pt-1">
                    <span className="text-[10px] text-slate-500">
                      {m.citations && m.citations.length > 0
                        ? `${m.citations.length} source citations`
                        : "JAN NIDHI DB"}
                    </span>
                    <button
                      type="button"
                      onClick={() => speakText(m.content)}
                      className="text-slate-500 hover:text-navy-800"
                      title="Read aloud"
                    >
                      <Volume2 className="h-3.5 w-3.5" />
                    </button>
                  </div>
                )}
              </div>
            ))}
            {loading && <div className="text-xs text-slate-500">Querying verified records...</div>}
          </div>

          <form
            onSubmit={(e) => {
              e.preventDefault();
              sendMessage();
            }}
            className="flex items-center gap-1.5 border-t border-slate-200 p-2.5"
          >
            <button
              type="button"
              onClick={startVoiceInput}
              className="rounded-lg border border-slate-200 p-2 text-slate-600 hover:bg-slate-100"
              title="Voice input"
            >
              <Mic className="h-4 w-4" />
            </button>
            <Input
              value={input}
              onChange={(e) => setInput(e.target.value)}
              placeholder={
                language === "hi" ? "प्रश्न पूछें..." : "Ask about funds, states, projects..."
              }
              className="h-9 text-xs"
            />
            <Button type="submit" size="sm" disabled={loading}>
              <Send className="h-3.5 w-3.5" />
            </Button>
          </form>
        </div>
      )}
    </div>
  );
}
