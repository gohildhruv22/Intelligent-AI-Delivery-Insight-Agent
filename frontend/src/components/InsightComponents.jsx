import React from 'react';
import { motion } from 'framer-motion';
import { HiOutlineExclamationTriangle, HiOutlineArrowTrendingUp, HiOutlineBolt, HiOutlineCheckCircle } from 'react-icons/hi2';
import { StatusBadge } from './Cards';

const categoryIcons = {
  risk: HiOutlineExclamationTriangle,
  trend: HiOutlineArrowTrendingUp,
  anomaly: HiOutlineBolt,
  recommendation: HiOutlineCheckCircle,
};

const categoryColors = {
  risk: 'border-red-500/30 bg-red-500/5',
  trend: 'border-blue-500/30 bg-blue-500/5',
  anomaly: 'border-amber-500/30 bg-amber-500/5',
  recommendation: 'border-emerald-500/30 bg-emerald-500/5',
};

export function InsightCard({ insight, index = 0 }) {
  const Icon = categoryIcons[insight.category] || HiOutlineBolt;
  const colorClass = categoryColors[insight.category] || categoryColors.recommendation;

  return (
    <motion.div
      initial={{ opacity: 0, x: -10 }}
      animate={{ opacity: 1, x: 0 }}
      transition={{ delay: index * 0.1 }}
      className={`rounded-xl border p-4 hover-card ${colorClass}`}
    >
      <div className="flex items-start gap-3">
        <div className="mt-0.5">
          <Icon className="w-5 h-5 text-dark-300" />
        </div>
        <div className="flex-1">
          <div className="flex items-center gap-2 mb-1">
            <h4 className="text-sm font-semibold text-white">{insight.title}</h4>
            {insight.severity && <StatusBadge status={insight.severity} />}
          </div>
          <p className="text-sm text-dark-300 leading-relaxed">{insight.description}</p>
          {insight.metric_value != null && (
            <div className="mt-2 inline-flex items-center gap-1.5 px-2.5 py-1 rounded-lg bg-dark-800/50">
              <span className="text-xs text-dark-400">{insight.metric_label || 'Value'}:</span>
              <span className="text-xs font-bold text-white">{insight.metric_value}</span>
            </div>
          )}
        </div>
      </div>
    </motion.div>
  );
}

export function ProjectRow({ project, onClick }) {
  const healthColor = (score) => {
    if (score >= 75) return 'text-emerald-400';
    if (score >= 50) return 'text-amber-400';
    return 'text-red-400';
  };

  return (
    <motion.tr
      initial={{ opacity: 0 }}
      animate={{ opacity: 1 }}
      className="border-b border-dark-700/30 hover:bg-dark-800/30 cursor-pointer transition-colors"
      onClick={() => onClick?.(project)}
    >
      <td className="px-4 py-3">
        <span className="text-sm font-medium text-white">{project.project_name}</span>
        <p className="text-xs text-dark-400">{project.client}</p>
      </td>
      <td className="px-4 py-3">
        <StatusBadge status={project.risk_level || project.status} />
      </td>
      <td className="px-4 py-3">
        <div className="flex items-center gap-2">
          <div className="flex-1 h-1.5 rounded-full bg-dark-700">
            <div
              className="h-full rounded-full bg-gradient-to-r from-primary-500 to-primary-400"
              style={{ width: `${project.completion_pct || 0}%` }}
            />
          </div>
          <span className="text-xs text-dark-300">{project.completion_pct}%</span>
        </div>
      </td>
      <td className={`px-4 py-3 text-sm font-semibold ${healthColor(project.health_score || 0)}`}>
        {project.health_score || '—'}
      </td>
      <td className="px-4 py-3 text-sm text-dark-300">{project.team_size}</td>
      <td className="px-4 py-3 text-sm text-dark-300">
        ${(parseInt(project.spent || 0) / 1000).toFixed(0)}k / ${(parseInt(project.budget || 0) / 1000).toFixed(0)}k
      </td>
    </motion.tr>
  );
}
