import React, { useState, useRef, useEffect } from 'react';
import { AnimatePresence } from 'framer-motion';
import { HiOutlineTrash, HiOutlineDocumentDuplicate } from 'react-icons/hi2';
import { GlassCard } from '../components/Cards';
import { ChatMessage, ChatInput, TypingIndicator } from '../components/ChatComponents';
import { InsightCard } from '../components/InsightComponents';
import { KPICard, HealthScoreRing } from '../components/Cards';
import useChatStore from '../store/chatStore';

export default function Chat() {
  const {
    messages,
    isLoading,
    currentInsights,
    currentKPIs,
    currentProjects,
    sendMessage,
    clearChat,
  } = useChatStore();
  const messagesEndRef = useRef(null);

  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages, isLoading]);

  return (
    <div className="flex gap-6 h-[calc(100vh-120px)]">
      {/* Chat Panel */}
      <div className="flex-1 flex flex-col glass rounded-2xl overflow-hidden">
        {/* Chat Header */}
        <div className="flex items-center justify-between px-5 py-3 border-b border-dark-700/50">
          <div className="flex items-center gap-3">
            <div className="w-8 h-8 rounded-lg bg-gradient-to-br from-primary-500 to-purple-600 flex items-center justify-center">
              <span className="text-white text-sm font-bold">AI</span>
            </div>
            <div>
              <h3 className="text-sm font-semibold text-white">Delivery Insight Agent</h3>
              <p className="text-xs text-dark-400">Powered by Groq + LangChain</p>
            </div>
          </div>
          <div className="flex items-center gap-2">
            <button
              onClick={clearChat}
              className="p-2 rounded-lg text-dark-400 hover:text-white hover:bg-dark-700/50 transition-colors"
              title="Clear chat"
            >
              <HiOutlineTrash className="w-4 h-4" />
            </button>
          </div>
        </div>

        {/* Messages */}
        <div className="flex-1 overflow-y-auto px-5 py-4">
          {messages.length === 0 && (
            <div className="flex flex-col items-center justify-center h-full text-center">
              <div className="w-16 h-16 rounded-2xl bg-gradient-to-br from-primary-500/20 to-purple-600/20 flex items-center justify-center mb-4">
                <span className="text-3xl">🤖</span>
              </div>
              <h3 className="text-lg font-semibold text-white mb-2">Welcome to Delivery Insight Agent</h3>
              <p className="text-sm text-dark-400 max-w-md">
                Ask me about project health, risks, team performance, or any delivery management question.
                I analyze your data using AI to provide actionable insights.
              </p>
            </div>
          )}

          {messages.map((msg, i) => (
            <ChatMessage key={i} message={msg} isUser={msg.role === 'user'} />
          ))}

          <AnimatePresence>
            {isLoading && <TypingIndicator />}
          </AnimatePresence>

          <div ref={messagesEndRef} />
        </div>

        {/* Input */}
        <ChatInput onSend={sendMessage} isLoading={isLoading} />
      </div>

      {/* Side Panel — Insights */}
      <div className="hidden xl:flex flex-col w-80 gap-4 overflow-y-auto">
        {/* KPI Mini Cards */}
        {currentKPIs && (
          <GlassCard className="p-4">
            <h4 className="text-sm font-semibold text-white mb-3">Portfolio KPIs</h4>
            <div className="grid grid-cols-2 gap-3">
              <div className="text-center">
                <p className="text-2xl font-bold text-white">{currentKPIs.total_projects}</p>
                <p className="text-xs text-dark-400">Projects</p>
              </div>
              <div className="text-center">
                <p className="text-2xl font-bold text-emerald-400">{currentKPIs.on_track}</p>
                <p className="text-xs text-dark-400">On Track</p>
              </div>
              <div className="text-center">
                <p className="text-2xl font-bold text-amber-400">{currentKPIs.at_risk}</p>
                <p className="text-xs text-dark-400">At Risk</p>
              </div>
              <div className="text-center">
                <p className="text-2xl font-bold text-red-400">{currentKPIs.critical}</p>
                <p className="text-xs text-dark-400">Critical</p>
              </div>
            </div>
          </GlassCard>
        )}

        {/* Project Health Scores */}
        {currentProjects.length > 0 && (
          <GlassCard className="p-4">
            <h4 className="text-sm font-semibold text-white mb-3">Project Health</h4>
            <div className="space-y-3">
              {currentProjects.slice(0, 6).map((p, i) => (
                <div key={i} className="flex items-center justify-between">
                  <span className="text-xs text-dark-300 truncate flex-1 mr-2">{p.project_name}</span>
                  <HealthScoreRing score={p.health_score || 0} size={40} strokeWidth={4} />
                </div>
              ))}
            </div>
          </GlassCard>
        )}

        {/* Insights */}
        {currentInsights.length > 0 && (
          <GlassCard className="p-4">
            <h4 className="text-sm font-semibold text-white mb-3">Latest Insights</h4>
            <div className="space-y-3">
              {currentInsights.slice(0, 5).map((insight, i) => (
                <InsightCard key={i} insight={insight} index={i} />
              ))}
            </div>
          </GlassCard>
        )}
      </div>
    </div>
  );
}
