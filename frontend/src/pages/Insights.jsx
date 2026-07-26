import React, { useEffect, useState } from 'react';
import { motion } from 'framer-motion';
import { GlassCard, SectionHeader } from '../components/Cards';
import { InsightCard } from '../components/InsightComponents';
import useChatStore from '../store/chatStore';
import { apiService } from '../services/api';

export default function Insights() {
  const { currentInsights } = useChatStore();
  const [loading, setLoading] = useState(false);
  const [insights, setInsights] = useState(currentInsights);
  const [filter, setFilter] = useState('all');

  const fetchInsights = async () => {
    if (insights.length > 0) return;
    setLoading(true);
    try {
      const response = await apiService.sendQuery('Analyze all projects and identify key risks, trends, and anomalies with recommendations');
      if (response.insights) {
        setInsights(response.insights);
      }
    } catch (err) {
      console.error('Failed to fetch insights:', err);
    }
    setLoading(false);
  };

  useEffect(() => {
    fetchInsights();
  }, []);

  const filteredInsights = filter === 'all'
    ? insights
    : insights.filter((i) => i.category === filter);

  const categories = ['all', 'risk', 'trend', 'anomaly', 'recommendation'];

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-white">Insights</h1>
        <p className="text-sm text-dark-400 mt-1">AI-generated delivery insights and recommendations</p>
      </div>

      {/* Filter Tabs */}
      <div className="flex gap-2">
        {categories.map((cat) => (
          <button
            key={cat}
            onClick={() => setFilter(cat)}
            className={`px-4 py-2 rounded-lg text-sm font-medium transition-all ${
              filter === cat
                ? 'bg-primary-500/20 text-primary-400 border border-primary-500/30'
                : 'text-dark-400 hover:text-white hover:bg-dark-800'
            }`}
          >
            {cat.charAt(0).toUpperCase() + cat.slice(1)}
            {cat !== 'all' && (
              <span className="ml-1.5 text-xs">
                ({insights.filter((i) => i.category === cat).length})
              </span>
            )}
          </button>
        ))}
      </div>

      {/* Insights Grid */}
      {loading ? (
        <GlassCard className="flex items-center justify-center py-16">
          <div className="text-center">
            <div className="w-12 h-12 rounded-full border-4 border-primary-500 border-t-transparent animate-spin mx-auto mb-4" />
            <p className="text-sm text-dark-400">AI is analyzing your projects...</p>
          </div>
        </GlassCard>
      ) : filteredInsights.length > 0 ? (
        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
          {filteredInsights.map((insight, i) => (
            <InsightCard key={i} insight={insight} index={i} />
          ))}
        </div>
      ) : (
        <GlassCard className="flex flex-col items-center justify-center py-16">
          <p className="text-4xl mb-4">🔍</p>
          <p className="text-sm text-dark-400">
            No insights available yet. Try asking a question in the Chat to generate insights.
          </p>
        </GlassCard>
      )}

      {/* Summary Stats */}
      {insights.length > 0 && (
        <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
          {categories.filter((c) => c !== 'all').map((cat) => {
            const count = insights.filter((i) => i.category === cat).length;
            const colorMap = {
              risk: 'text-red-400',
              trend: 'text-blue-400',
              anomaly: 'text-amber-400',
              recommendation: 'text-emerald-400',
            };
            return (
              <GlassCard key={cat} className="text-center p-4">
                <p className={`text-3xl font-bold ${colorMap[cat]}`}>{count}</p>
                <p className="text-xs text-dark-400 mt-1 capitalize">{cat}s</p>
              </GlassCard>
            );
          })}
        </div>
      )}
    </div>
  );
}
