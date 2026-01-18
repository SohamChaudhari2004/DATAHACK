"use client";

import React, { useState } from "react";
import { useQuery, useMutation } from "@tanstack/react-query";
import { Sidebar, Header } from "@/components/layout/Navigation";
import { Card, CardHeader, CardTitle, CardContent, CardDescription } from "@/components/ui/Card";
import { LoadingSpinner } from "@/components/ui/Loading";
import { insightsApi } from "@/lib/api";
import { getPriorityColor } from "@/lib/utils";
import {
  Sparkles,
  Send,
  Lightbulb,
  Target,
  MessageSquare,
  CheckCircle,
  Bot,
  Wrench,
  User,
} from "lucide-react";
import ReactMarkdown from "react-markdown";
import remarkGfm from "remark-gfm";

const AGENT_ICONS: Record<string, React.ReactNode> = {
  data_scientist: <Bot className="w-4 h-4" />,
  policy_analyst: <Target className="w-4 h-4" />,
  geographic_analyst: <Sparkles className="w-4 h-4" />,
  forecaster: <Lightbulb className="w-4 h-4" />,
};

interface ChatMessage {
  role: "user" | "assistant";
  content: string;
  agent?: string | null;
  tools?: string[];
}

export default function InsightsPage() {
  const [sidebarOpen, setSidebarOpen] = useState(false);
  const [question, setQuestion] = useState("");
  const [selectedAgent, setSelectedAgent] = useState<string | null>(null);
  const [chatHistory, setChatHistory] = useState<ChatMessage[]>([]);

  const { data: autoInsights, isLoading: insightsLoading } = useQuery({
    queryKey: ["auto-insights"],
    queryFn: insightsApi.getAutoInsights,
  });

  const { data: recommendations, isLoading: recsLoading } = useQuery({
    queryKey: ["recommendations"],
    queryFn: insightsApi.getRecommendations,
  });

  const { data: agents } = useQuery({
    queryKey: ["agents"],
    queryFn: insightsApi.getAgents,
  });

  const queryMutation = useMutation({
    mutationFn: (q: string) => insightsApi.query(q, undefined, selectedAgent || undefined),
    onSuccess: (data) => {
      setChatHistory((prev) => [
        ...prev,
        {
          role: "assistant",
          content: data.insight,
          agent: data.agent_used,
          tools: data.tools_used,
        },
      ]);
    },
  });

  const handleSubmitQuestion = (e: React.FormEvent) => {
    e.preventDefault();
    if (!question.trim()) return;

    setChatHistory((prev) => [...prev, { role: "user", content: question }]);
    queryMutation.mutate(question);
    setQuestion("");
  };

  return (
    <div className="min-h-screen bg-gray-950">
      <Sidebar isOpen={sidebarOpen} onClose={() => setSidebarOpen(false)} />

      <div className="lg:ml-64">
        <Header onMenuClick={() => setSidebarOpen(true)} />

        <main className="p-6">
          {/* Page Header */}
          <div className="mb-8">
            <h1 className="text-3xl font-bold gradient-text mb-2">
              AI-Powered Insights
            </h1>
            <p className="text-gray-400">
              Multi-agent analysis system with specialized AI agents
            </p>
          </div>

          <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
            {/* Chat Interface */}
            <Card className="flex flex-col h-[650px]">
              <CardHeader>
                <CardTitle className="flex items-center gap-2">
                  <MessageSquare className="w-5 h-5 text-blue-400" />
                  Ask Questions
                </CardTitle>
                <CardDescription>
                  Select an agent or let the system auto-select
                </CardDescription>
              </CardHeader>
              <CardContent className="flex-1 flex flex-col">
                {/* Agent Selection */}
                <div className="mb-4">
                  <label className="text-xs font-medium text-gray-400 uppercase mb-2 block">
                    Select Agent (Optional)
                  </label>
                  <div className="flex flex-wrap gap-2">
                    <button
                      onClick={() => setSelectedAgent(null)}
                      className={`px-3 py-1.5 rounded-lg text-xs font-medium transition-all ${
                        selectedAgent === null
                          ? "bg-blue-500 text-white"
                          : "bg-white/5 text-gray-400 hover:bg-white/10"
                      }`}
                    >
                      Auto-Select
                    </button>
                    {agents?.map((agent) => (
                      <button
                        key={agent.id}
                        onClick={() => setSelectedAgent(agent.id)}
                        className={`px-3 py-1.5 rounded-lg text-xs font-medium transition-all flex items-center gap-1.5 ${
                          selectedAgent === agent.id
                            ? "bg-purple-500 text-white"
                            : "bg-white/5 text-gray-400 hover:bg-white/10"
                        }`}
                        title={agent.description}
                      >
                        {AGENT_ICONS[agent.id] || <Bot className="w-4 h-4" />}
                        {agent.name}
                      </button>
                    ))}
                  </div>
                </div>

                {/* Chat Messages */}
                <div className="flex-1 overflow-y-auto space-y-4 mb-4 pr-2">
                  {chatHistory.length === 0 ? (
                    <div className="h-full flex flex-col items-center justify-center text-center p-4">
                      <Sparkles className="w-12 h-12 text-blue-400/50 mb-4" />
                      <p className="text-gray-400 text-sm mb-2">
                        Ask questions about the Aadhaar data in natural language
                      </p>
                      <div className="space-y-2 text-xs text-gray-500">
                        <p>Try: &quot;What are the top performing states?&quot;</p>
                        <p>Try: &quot;Identify vulnerable districts needing intervention&quot;</p>
                        <p>Try: &quot;Forecast enrollment for next 2 weeks&quot;</p>
                        <p>Try: &quot;Analyze the digital divide between urban and rural&quot;</p>
                      </div>
                    </div>
                  ) : (
                    chatHistory.map((msg, index) => (
                      <div
                        key={index}
                        className={`flex ${msg.role === "user" ? "justify-end" : "justify-start"}`}
                      >
                        <div
                          className={`max-w-[90%] rounded-xl overflow-hidden ${
                            msg.role === "user"
                              ? "bg-blue-500/20 border border-blue-500/30 p-3"
                              : "bg-white/5 border border-white/10 p-4 w-full"
                          }`}
                        >
                          {msg.role === "assistant" && msg.agent && (
                            <div className="flex items-center gap-2 mb-2 pb-2 border-b border-white/10">
                              <div className="flex items-center gap-1.5 text-xs text-purple-400">
                                <Bot className="w-3.5 h-3.5" />
                                <span className="font-medium">{msg.agent}</span>
                              </div>
                              {msg.tools && msg.tools.length > 0 && (
                                <div className="flex items-center gap-1 text-xs text-gray-500">
                                  <Wrench className="w-3 h-3" />
                                  {msg.tools.length} tool{msg.tools.length > 1 ? "s" : ""} used
                                </div>
                              )}
                            </div>
                          )}
                          {msg.role === "user" && (
                            <div className="flex items-center gap-1.5 text-xs text-blue-400 mb-1">
                              <User className="w-3.5 h-3.5" />
                              <span>You</span>
                            </div>
                          )}
                          
                          <div className={`prose prose-invert prose-sm max-w-none break-words ${msg.role === "user" ? "text-gray-200" : "text-gray-300"}`}>
                            {msg.role === "user" ? (
                              <p className="whitespace-pre-wrap">{msg.content}</p>
                            ) : (
                              <ReactMarkdown 
                                remarkPlugins={[remarkGfm]}
                                components={{
                                  table: ({node, ...props}: any) => (
                                    <div className="overflow-x-auto my-4 border border-white/10 rounded-lg">
                                      <table {...props} className="min-w-full divide-y divide-white/10 text-sm" />
                                    </div>
                                  ),
                                  thead: ({node, ...props}: any) => <thead {...props} className="bg-white/5" />,
                                  th: ({node, ...props}: any) => <th {...props} className="px-3 py-2 text-left text-xs font-medium text-gray-300 uppercase tracking-wider" />,
                                  td: ({node, ...props}: any) => <td {...props} className="px-3 py-2 whitespace-nowrap text-gray-400 border-t border-white/5" />,
                                  p: ({node, ...props}: any) => <p {...props} className="mb-2 last:mb-0" />,
                                  ul: ({node, ...props}: any) => <ul {...props} className="list-disc pl-4 mb-2 space-y-1" />,
                                  ol: ({node, ...props}: any) => <ol {...props} className="list-decimal pl-4 mb-2 space-y-1" />,
                                  li: ({node, ...props}: any) => <li {...props} className="text-gray-300" />,
                                  strong: ({node, ...props}: any) => <strong {...props} className="text-white font-semibold" />,
                                  a: ({node, ...props}: any) => <a {...props} className="text-blue-400 hover:text-blue-300 underline" target="_blank" rel="noopener noreferrer" />,
                                  code: ({node, ...props}: any) => <code {...props} className="bg-black/30 px-1 py-0.5 rounded text-xs font-mono text-purple-300" />,
                                }}
                              >
                                {msg.content}
                              </ReactMarkdown>
                            )}
                          </div>

                          {msg.tools && msg.tools.length > 0 && (
                            <div className="mt-2 pt-2 border-t border-white/10">
                              <div className="flex flex-wrap gap-1">
                                {msg.tools.map((tool, i) => (
                                  <span
                                    key={i}
                                    className="px-1.5 py-0.5 bg-white/10 rounded text-xs text-gray-400"
                                  >
                                    {tool}
                                  </span>
                                ))}
                              </div>
                            </div>
                          )}
                        </div>
                      </div>
                    ))
                  )}
                  {queryMutation.isPending && (
                    <div className="flex justify-start">
                      <div className="bg-white/5 border border-white/10 rounded-xl p-4">
                        <div className="flex items-center gap-2">
                          <LoadingSpinner size="sm" />
                          <span className="text-sm text-gray-400">Agent analyzing...</span>
                        </div>
                      </div>
                    </div>
                  )}
                </div>

                {/* Input Form */}
                <form onSubmit={handleSubmitQuestion} className="flex gap-2">
                  <input
                    type="text"
                    value={question}
                    onChange={(e) => setQuestion(e.target.value)}
                    placeholder="Ask a question about the data..."
                    className="flex-1 px-4 py-2 bg-white/5 border border-white/10 rounded-xl text-white placeholder-gray-500 focus:outline-none focus:ring-2 focus:ring-blue-500/50"
                  />
                  <button
                    type="submit"
                    disabled={queryMutation.isPending || !question.trim()}
                    className="px-4 py-2 bg-blue-500 hover:bg-blue-600 disabled:opacity-50 disabled:cursor-not-allowed rounded-xl transition-colors"
                  >
                    <Send className="w-5 h-5 text-white" />
                  </button>
                </form>
              </CardContent>
            </Card>

            {/* Auto Insights */}
            <div className="space-y-6">
              {/* Available Agents */}
              <Card>
                <CardHeader>
                  <CardTitle className="flex items-center gap-2">
                    <Bot className="w-5 h-5 text-purple-400" />
                    Available AI Agents
                  </CardTitle>
                </CardHeader>
                <CardContent>
                  <div className="grid grid-cols-2 gap-3">
                    {agents?.map((agent) => (
                      <div
                        key={agent.id}
                        className="p-3 rounded-lg bg-white/5 border border-white/10"
                      >
                        <div className="flex items-center gap-2 mb-1">
                          {AGENT_ICONS[agent.id] || <Bot className="w-4 h-4 text-purple-400" />}
                          <span className="text-sm font-medium text-white">{agent.name}</span>
                        </div>
                        <p className="text-xs text-gray-400">{agent.description}</p>
                      </div>
                    ))}
                  </div>
                </CardContent>
              </Card>

              {/* Key Findings */}
              <Card>
                <CardHeader>
                  <CardTitle className="flex items-center gap-2">
                    <Lightbulb className="w-5 h-5 text-amber-400" />
                    Key Findings
                  </CardTitle>
                </CardHeader>
                <CardContent>
                  {insightsLoading ? (
                    <LoadingSpinner />
                  ) : (
                    <ul className="space-y-3">
                      {autoInsights?.key_findings.map((finding, index) => (
                        <li key={index} className="flex items-start gap-3 text-sm">
                          <CheckCircle className="w-4 h-4 text-green-400 mt-0.5 shrink-0" />
                          <span className="text-gray-300">{finding}</span>
                        </li>
                      ))}
                    </ul>
                  )}
                </CardContent>
              </Card>

              {/* Trends */}
              <Card>
                <CardHeader>
                  <CardTitle className="flex items-center gap-2">
                    <Target className="w-5 h-5 text-purple-400" />
                    Observed Trends
                  </CardTitle>
                </CardHeader>
                <CardContent>
                  {insightsLoading ? (
                    <LoadingSpinner />
                  ) : (
                    <ul className="space-y-2">
                      {autoInsights?.trends.map((trend, index) => (
                        <li
                          key={index}
                          className="flex items-center gap-2 text-sm text-gray-300"
                        >
                          <span className="w-1.5 h-1.5 rounded-full bg-purple-400" />
                          {trend}
                        </li>
                      ))}
                    </ul>
                  )}
                </CardContent>
              </Card>
            </div>
          </div>

          {/* Policy Recommendations */}
          <div className="mt-8">
            <h2 className="text-xl font-semibold text-white mb-4 flex items-center gap-2">
              <Target className="w-5 h-5 text-emerald-400" />
              Policy Recommendations
            </h2>

            {recsLoading ? (
              <LoadingSpinner />
            ) : (
              <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
                {recommendations?.recommendations.map((rec, index) => (
                  <Card key={index} hover>
                    <CardContent className="pt-6">
                      <div className="flex items-start justify-between mb-3">
                        <span
                          className="px-2 py-1 rounded text-xs font-medium"
                          style={{
                            backgroundColor: `${getPriorityColor(rec.priority)}20`,
                            color: getPriorityColor(rec.priority),
                          }}
                        >
                          {rec.priority} PRIORITY
                        </span>
                        <span className="text-xs text-gray-500">{rec.category}</span>
                      </div>

                      <h3 className="text-white font-semibold mb-2">{rec.title}</h3>
                      <p className="text-gray-400 text-sm mb-4">{rec.description}</p>

                      <div className="flex items-center justify-between text-xs">
                        <span className="text-emerald-400">{rec.expected_impact}</span>
                        <span className="text-gray-500">{rec.timeline}</span>
                      </div>
                    </CardContent>
                  </Card>
                ))}
              </div>
            )}
          </div>
        </main>
      </div>
    </div>
  );
}
