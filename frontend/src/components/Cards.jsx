import React from 'react';
import { motion } from 'framer-motion';
import clsx from 'clsx';

export function KPICard({ title, value, subtitle, icon: Icon, color = 'blue', delay = 0 }) {
  const colorMap = {
    blue: 'from-primary-500/20 to-primary-600/5 border-primary-500/30 text-primary-400',
    green: 'from-emerald-500/20 to-emerald-600/5 border-emerald-500/30 text-emerald-400',
    amber: 'from-amber-500/20 to-amber-600/5 border-amber-500/30 text-amber-400',
    red: 'from-red-500/20 to-red-600/5 border-red-500/30 text-red-400',
    purple: 'from-purple-500/20 to-purple-600/5 border-purple-500/30 text-purple-400',
  };

  return (
    <motion.div
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ delay: delay * 0.1, duration: 0.4 }}
      className={clsx(
        'relative overflow-hidden rounded-2xl border p-5 bg-gradient-to-br hover-card',
        colorMap[color]
      )}
    >
      <div className="flex items-start justify-between">
        <div>
          <p className="text-sm text-dark-400 font-medium">{title}</p>
          <p className="text-3xl font-bold text-white mt-1">{value}</p>
          {subtitle && <p className="text-xs text-dark-400 mt-1">{subtitle}</p>}
        </div>
        {Icon && (
          <div className={clsx('p-2.5 rounded-xl bg-dark-800/50')}>
            <Icon className="w-6 h-6" />
          </div>
        )}
      </div>
      {/* Decorative element */}
      <div className="absolute -bottom-4 -right-4 w-24 h-24 rounded-full bg-gradient-to-br from-white/5 to-transparent" />
    </motion.div>
  );
}

export function StatusBadge({ status }) {
  const statusConfig = {
    on_track: { label: 'On Track', className: 'status-on-track' },
    at_risk: { label: 'At Risk', className: 'status-at-risk' },
    critical: { label: 'Critical', className: 'status-critical' },
    completed: { label: 'Completed', className: 'status-completed' },
    active: { label: 'Active', className: 'status-on-track' },
    on_hold: { label: 'On Hold', className: 'status-at-risk' },
    low: { label: 'Low', className: 'status-on-track' },
    medium: { label: 'Medium', className: 'status-at-risk' },
    high: { label: 'High', className: 'status-critical' },
  };

  const config = statusConfig[status] || { label: status, className: 'status-on-track' };

  return <span className={`status-badge ${config.className}`}>{config.label}</span>;
}

export function HealthScoreRing({ score, size = 80, strokeWidth = 6 }) {
  const radius = (size - strokeWidth) / 2;
  const circumference = radius * 2 * Math.PI;
  const offset = circumference - (score / 100) * circumference;

  const getColor = (s) => {
    if (s >= 75) return '#10b981';
    if (s >= 50) return '#f59e0b';
    if (s >= 25) return '#f97316';
    return '#ef4444';
  };

  return (
    <div className="relative inline-flex items-center justify-center">
      <svg width={size} height={size} className="-rotate-90">
        <circle
          cx={size / 2}
          cy={size / 2}
          r={radius}
          fill="none"
          stroke="rgba(255,255,255,0.1)"
          strokeWidth={strokeWidth}
        />
        <motion.circle
          cx={size / 2}
          cy={size / 2}
          r={radius}
          fill="none"
          stroke={getColor(score)}
          strokeWidth={strokeWidth}
          strokeLinecap="round"
          strokeDasharray={circumference}
          initial={{ strokeDashoffset: circumference }}
          animate={{ strokeDashoffset: offset }}
          transition={{ duration: 1, ease: 'easeOut' }}
        />
      </svg>
      <span className="absolute text-sm font-bold text-white">{score}</span>
    </div>
  );
}

export function LoadingDots() {
  return (
    <div className="flex items-center gap-1.5">
      {[0, 1, 2].map((i) => (
        <motion.div
          key={i}
          className="w-2 h-2 rounded-full bg-primary-400"
          animate={{ y: [0, -6, 0] }}
          transition={{ duration: 0.6, delay: i * 0.15, repeat: Infinity }}
        />
      ))}
    </div>
  );
}

export function GlassCard({ children, className = '', ...props }) {
  return (
    <div className={clsx('glass rounded-2xl p-6', className)} {...props}>
      {children}
    </div>
  );
}

export function SectionHeader({ title, subtitle, action }) {
  return (
    <div className="flex items-center justify-between mb-6">
      <div>
        <h2 className="text-xl font-bold text-white">{title}</h2>
        {subtitle && <p className="text-sm text-dark-400 mt-0.5">{subtitle}</p>}
      </div>
      {action}
    </div>
  );
}
