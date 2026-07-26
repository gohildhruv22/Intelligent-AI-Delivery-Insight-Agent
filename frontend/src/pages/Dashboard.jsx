import React, { useEffect } from 'react';
import { motion } from 'framer-motion';
import {
  HiOutlineRectangleStack,
  HiOutlineExclamationTriangle,
  HiOutlineBolt,
  HiOutlineUsers,
  HiOutlineCurrencyDollar,
  HiOutlineChartBar,
} from 'react-icons/hi2';
import { KPICard, GlassCard, SectionHeader, HealthScoreRing } from '../components/Cards';
import { ProjectHealthChart, RiskDistributionChart, SprintVelocityChart, BudgetChart } from '../components/Charts';
import { ProjectRow } from '../components/InsightComponents';
import useProjectStore from '../store/projectStore';

export default function Dashboard() {
  const { projects, sprints, kpis, loading, error, fetchDashboardData } = useProjectStore();

  useEffect(() => {
    fetchDashboardData();
  }, []);

  // Calculate KPIs from project data
  const totalProjects = projects.length;
  const activeProjects = projects.filter((p) => p.status === 'active').length;
  const atRisk = projects.filter((p) => ['high', 'critical'].includes(p.risk_level)).length;
  const avgVelocity = projects.length
    ? (projects.reduce((sum, p) => sum + parseFloat(p.sprint_velocity || 0), 0) / projects.length).toFixed(1)
    : 0;
  const totalTeam = projects.reduce((sum, p) => sum + parseInt(p.team_size || 0), 0);
  const totalBudget = projects.reduce((sum, p) => sum + parseInt(p.budget || 0), 0);
  const totalSpent = projects.reduce((sum, p) => sum + parseInt(p.spent || 0), 0);

  return (
    <div className="space-y-6">
      {/* Header */}
      <div>
        <h1 className="text-2xl font-bold text-white">Dashboard</h1>
        <p className="text-sm text-dark-400 mt-1">Portfolio overview and key delivery metrics</p>
      </div>

      {error && (
        <div
          className={
            projects.length
              ? 'rounded-lg border border-amber-500/40 bg-amber-950/30 px-4 py-3 text-sm text-amber-100'
              : 'rounded-lg border border-red-500/40 bg-red-950/40 px-4 py-3 text-sm text-red-200'
          }
          role="alert"
        >
          <p className={`font-medium ${projects.length ? 'text-amber-50' : 'text-red-100'}`}>
            {projects.length ? 'Some data could not be loaded' : 'Could not load data from the API'}
          </p>
          <p className={`mt-1 ${projects.length ? 'text-amber-100/90' : 'text-red-200/90'}`}>{error}</p>
          {!projects.length && (
            <p className="mt-2 text-xs text-red-300/80">
              Start this app&apos;s backend from the project <code className="rounded bg-dark-800 px-1">backend</code>{' '}
              folder (<code className="rounded bg-dark-800 px-1">python main.py</code>) and ensure its port matches{' '}
              <code className="rounded bg-dark-800 px-1">VITE_API_PROXY_TARGET</code> (default{' '}
              <code className="rounded bg-dark-800 px-1">http://127.0.0.1:8002</code>).
            </p>
          )}
        </div>
      )}

      {/* KPI Cards */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 xl:grid-cols-6 gap-4">
        <KPICard
          title="Total Projects"
          value={totalProjects}
          subtitle={`${activeProjects} active`}
          icon={HiOutlineRectangleStack}
          color="blue"
          delay={0}
        />
        <KPICard
          title="At Risk"
          value={atRisk}
          subtitle="high/critical"
          icon={HiOutlineExclamationTriangle}
          color={atRisk > 3 ? 'red' : 'amber'}
          delay={1}
        />
        <KPICard
          title="Avg Velocity"
          value={avgVelocity}
          subtitle="story points/sprint"
          icon={HiOutlineBolt}
          color="purple"
          delay={2}
        />
        <KPICard
          title="Team Size"
          value={totalTeam}
          subtitle="across all projects"
          icon={HiOutlineUsers}
          color="green"
          delay={3}
        />
        <KPICard
          title="Total Budget"
          value={`$${(totalBudget / 1000000).toFixed(1)}M`}
          subtitle={`$${(totalSpent / 1000000).toFixed(1)}M spent`}
          icon={HiOutlineCurrencyDollar}
          color="blue"
          delay={4}
        />
        <KPICard
          title="Budget Used"
          value={`${totalBudget ? ((totalSpent / totalBudget) * 100).toFixed(0) : 0}%`}
          subtitle="overall utilization"
          icon={HiOutlineChartBar}
          color={totalSpent / totalBudget > 0.85 ? 'red' : 'green'}
          delay={5}
        />
      </div>

      {/* Charts Row */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <GlassCard>
          <SectionHeader title="Project Health" subtitle="Health score comparison across projects" />
          <ProjectHealthChart
            data={projects.map((p) => ({
              project_name: p.project_name,
              health_score:
                p.health_score != null && p.health_score !== ''
                  ? parseFloat(p.health_score)
                  : parseFloat(p.sprint_velocity || 0) * 10,
              sprint_velocity: parseFloat(p.sprint_velocity || 0),
              team_utilization: parseFloat(p.team_utilization || 0),
            }))}
          />
        </GlassCard>

        <GlassCard>
          <SectionHeader title="Risk Distribution" subtitle="Projects by risk level" />
          <RiskDistributionChart data={projects} />
        </GlassCard>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <GlassCard>
          <SectionHeader title="Sprint Performance" subtitle="Points planned vs completed" />
          <SprintVelocityChart data={sprints} />
        </GlassCard>

        <GlassCard>
          <SectionHeader title="Budget Overview" subtitle="Budget vs expenditure" />
          <BudgetChart data={projects.filter((p) => p.status === 'active')} />
        </GlassCard>
      </div>

      {/* Projects Table */}
      <GlassCard>
        <SectionHeader title="All Projects" subtitle={`${totalProjects} projects in portfolio`} />
        <div className="overflow-x-auto">
          <table className="w-full">
            <thead>
              <tr className="border-b border-dark-700/50">
                <th className="text-left px-4 py-3 text-xs font-semibold text-dark-400 uppercase tracking-wider">Project</th>
                <th className="text-left px-4 py-3 text-xs font-semibold text-dark-400 uppercase tracking-wider">Risk</th>
                <th className="text-left px-4 py-3 text-xs font-semibold text-dark-400 uppercase tracking-wider">Progress</th>
                <th className="text-left px-4 py-3 text-xs font-semibold text-dark-400 uppercase tracking-wider">Health</th>
                <th className="text-left px-4 py-3 text-xs font-semibold text-dark-400 uppercase tracking-wider">Team</th>
                <th className="text-left px-4 py-3 text-xs font-semibold text-dark-400 uppercase tracking-wider">Budget</th>
              </tr>
            </thead>
            <tbody>
              {projects.map((project) => (
                <ProjectRow key={project.project_id} project={project} />
              ))}
            </tbody>
          </table>
        </div>
      </GlassCard>
    </div>
  );
}
