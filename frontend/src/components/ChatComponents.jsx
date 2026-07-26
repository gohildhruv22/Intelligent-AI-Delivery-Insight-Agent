import React, { useState, useRef, useEffect } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import ReactMarkdown from 'react-markdown';
import { HiOutlinePaperAirplane, HiOutlineSparkles } from 'react-icons/hi2';
import { LoadingDots } from './Cards';

export function ChatMessage({ message, isUser }) {
  return (
    <motion.div
      initial={{ opacity: 0, y: 10 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.3 }}
      className={`flex ${isUser ? 'justify-end' : 'justify-start'} mb-4`}
    >
      <div
        className={`max-w-[80%] rounded-2xl px-5 py-3.5 ${
          isUser
            ? 'bg-gradient-to-r from-primary-600 to-primary-500 text-white rounded-br-md'
            : 'glass text-dark-200 rounded-bl-md'
        }`}
      >
        {isUser ? (
          <p className="text-sm leading-relaxed">{message.content}</p>
        ) : (
          <div className="markdown-content text-sm leading-relaxed">
            <ReactMarkdown>{message.content}</ReactMarkdown>
          </div>
        )}
        {message.timestamp && (
          <p className={`text-xs mt-2 ${isUser ? 'text-primary-200' : 'text-dark-500'}`}>
            {new Date(message.timestamp).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })}
          </p>
        )}
      </div>
    </motion.div>
  );
}

export function ChatInput({ onSend, isLoading }) {
  const [input, setInput] = useState('');
  const inputRef = useRef(null);

  const handleSubmit = (e) => {
    e.preventDefault();
    if (input.trim() && !isLoading) {
      onSend(input.trim());
      setInput('');
    }
  };

  const quickQueries = [
    "What is the health of our projects?",
    "Which projects are at risk?",
    "Give me a summarized report with insights",
    "Show sprint performance analysis",
  ];

  return (
    <div className="border-t border-dark-700/50 p-4">
      {/* Quick query chips */}
      <div className="flex flex-wrap gap-2 mb-3">
        {quickQueries.map((q, i) => (
          <button
            key={i}
            onClick={() => onSend(q)}
            disabled={isLoading}
            className="text-xs px-3 py-1.5 rounded-full border border-dark-600 text-dark-300 hover:border-primary-500 hover:text-primary-400 transition-colors disabled:opacity-50"
          >
            {q}
          </button>
        ))}
      </div>

      <form onSubmit={handleSubmit} className="flex items-center gap-3">
        <div className="flex-1 relative">
          <HiOutlineSparkles className="absolute left-4 top-1/2 -translate-y-1/2 w-5 h-5 text-dark-500" />
          <input
            ref={inputRef}
            type="text"
            value={input}
            onChange={(e) => setInput(e.target.value)}
            placeholder="Ask about project health, risks, or insights..."
            disabled={isLoading}
            className="w-full pl-12 pr-4 py-3.5 bg-dark-800 border border-dark-600 rounded-xl text-sm text-white placeholder-dark-500 focus:outline-none focus:border-primary-500 focus:ring-1 focus:ring-primary-500/50 transition-all disabled:opacity-50"
          />
        </div>
        <motion.button
          type="submit"
          disabled={!input.trim() || isLoading}
          whileHover={{ scale: 1.05 }}
          whileTap={{ scale: 0.95 }}
          className="p-3.5 bg-gradient-to-r from-primary-600 to-primary-500 rounded-xl text-white disabled:opacity-50 disabled:cursor-not-allowed shadow-lg shadow-primary-500/25 hover:shadow-primary-500/40 transition-shadow"
        >
          {isLoading ? <LoadingDots /> : <HiOutlinePaperAirplane className="w-5 h-5" />}
        </motion.button>
      </form>
    </div>
  );
}

export function TypingIndicator() {
  return (
    <motion.div
      initial={{ opacity: 0, y: 10 }}
      animate={{ opacity: 1, y: 0 }}
      exit={{ opacity: 0, y: -10 }}
      className="flex justify-start mb-4"
    >
      <div className="glass rounded-2xl rounded-bl-md px-5 py-4">
        <div className="flex items-center gap-2">
          <LoadingDots />
          <span className="text-xs text-dark-400">Agent is thinking...</span>
        </div>
      </div>
    </motion.div>
  );
}
