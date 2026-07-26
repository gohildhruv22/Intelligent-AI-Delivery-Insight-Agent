import React, { useState } from 'react';
import { motion } from 'framer-motion';
import { HiOutlineDocumentArrowDown, HiOutlineArrowPath } from 'react-icons/hi2';
import ReactMarkdown from 'react-markdown';
import { GlassCard, SectionHeader } from '../components/Cards';
import useChatStore from '../store/chatStore';
import { apiService } from '../services/api';

export default function Reports() {
  const [reportContent, setReportContent] = useState('');
  const [isHtml, setIsHtml] = useState(false);
  const [loading, setLoading] = useState(false);
  const [reportType, setReportType] = useState('portfolio');

  const reportTypes = [
    { id: 'portfolio', label: 'Portfolio Summary', query: 'Generate a comprehensive portfolio summary report with KPIs, health scores, risks, and recommendations for all projects' },
    { id: 'risk', label: 'Risk Assessment', query: 'Generate a detailed risk assessment report for all projects, including risk scores, impact analysis, and mitigation strategies' },
    { id: 'sprint', label: 'Sprint Analysis', query: 'Generate a sprint performance report analyzing velocity, completion rates, blockers, and team capacity across all projects' },
    { id: 'budget', label: 'Budget Report', query: 'Generate a budget analysis report showing budget utilization, variance analysis, and forecasting for all projects' },
  ];

  const generateReport = async () => {
    setLoading(true);
    try {
      const selectedReport = reportTypes.find((r) => r.id === reportType);
      const response = await apiService.sendQuery(selectedReport.query);
      if (response.report_html) {
        setReportContent(response.report_html);
        setIsHtml(true);
      } else if (response.answer) {
        setReportContent(response.answer);
        setIsHtml(false);
      }
    } catch (err) {
      console.error('Report generation failed:', err);
      setReportContent('Failed to generate report. Please try again.');
      setIsHtml(false);
    }
    setLoading(false);
  };

  const exportReport = () => {
    if (!reportContent) return;
    const fullHtml = `
      <!DOCTYPE html>
      <html>
      <head>
        <title>Delivery Insight Report</title>
        <style>
          body { font-family: 'Inter', system-ui, sans-serif; max-width: 900px; margin: 0 auto; padding: 40px; background: #0f172a; color: #e2e8f0; }
          h1 { color: #f1f5f9; } h2 { color: #e2e8f0; border-bottom: 1px solid #334155; padding-bottom: 8px; }
          table { width: 100%; border-collapse: collapse; margin: 16px 0; }
          th, td { padding: 8px 12px; border: 1px solid #334155; text-align: left; }
          th { background: #1e293b; } .badge { padding: 2px 8px; border-radius: 12px; font-size: 12px; }
        </style>
      </head>
      <body>${reportContent}</body>
      </html>
    `;
    const blob = new Blob([fullHtml], { type: 'text/html' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = `delivery-report-${reportType}-${new Date().toISOString().split('T')[0]}.html`;
    a.click();
    URL.revokeObjectURL(url);
  };

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-white">Reports</h1>
        <p className="text-sm text-dark-400 mt-1">Generate AI-powered delivery reports</p>
      </div>

      {/* Report Type Selector */}
      <GlassCard>
        <SectionHeader title="Generate Report" subtitle="Select a report type and generate" />
        <div className="grid grid-cols-2 md:grid-cols-4 gap-3 mb-4">
          {reportTypes.map((rt) => (
            <button
              key={rt.id}
              onClick={() => setReportType(rt.id)}
              className={`p-4 rounded-xl text-sm font-medium text-left transition-all ${
                reportType === rt.id
                  ? 'bg-primary-500/15 border border-primary-500/30 text-primary-400'
                  : 'border border-dark-600 text-dark-300 hover:border-dark-500'
              }`}
            >
              {rt.label}
            </button>
          ))}
        </div>

        <div className="flex gap-3">
          <motion.button
            whileHover={{ scale: 1.02 }}
            whileTap={{ scale: 0.98 }}
            onClick={generateReport}
            disabled={loading}
            className="flex items-center gap-2 px-6 py-2.5 bg-gradient-to-r from-primary-600 to-primary-500 rounded-xl text-sm font-medium text-white disabled:opacity-50 shadow-lg shadow-primary-500/25"
          >
            {loading ? (
              <>
                <HiOutlineArrowPath className="w-4 h-4 animate-spin" />
                Generating...
              </>
            ) : (
              <>
                <HiOutlineArrowPath className="w-4 h-4" />
                Generate Report
              </>
            )}
          </motion.button>

          {reportContent && (
            <button
              onClick={exportReport}
              className="flex items-center gap-2 px-6 py-2.5 border border-dark-600 rounded-xl text-sm font-medium text-dark-300 hover:text-white hover:border-dark-400 transition-colors"
            >
              <HiOutlineDocumentArrowDown className="w-4 h-4" />
              Export HTML
            </button>
          )}
        </div>
      </GlassCard>

      {/* Report Viewer */}
      {loading ? (
        <GlassCard className="flex items-center justify-center py-20">
          <div className="text-center">
            <div className="w-12 h-12 rounded-full border-4 border-primary-500 border-t-transparent animate-spin mx-auto mb-4" />
            <p className="text-sm text-dark-400">AI is generating your report...</p>
            <p className="text-xs text-dark-500 mt-1">This may take a few seconds</p>
          </div>
        </GlassCard>
      ) : reportContent ? (
        <GlassCard>
          <SectionHeader
            title="Generated Report"
            subtitle={`${reportTypes.find((r) => r.id === reportType)?.label} — ${new Date().toLocaleDateString()}`}
          />
          {isHtml ? (
            <div
              className="report-html-content prose prose-invert max-w-none text-sm leading-relaxed"
              dangerouslySetInnerHTML={{ __html: reportContent }}
            />
          ) : (
            <div className="markdown-content prose prose-invert max-w-none text-sm leading-relaxed">
              <ReactMarkdown>{reportContent}</ReactMarkdown>
            </div>
          )}
        </GlassCard>
      ) : (
        <GlassCard className="flex flex-col items-center justify-center py-20">
          <p className="text-4xl mb-4">📊</p>
          <p className="text-sm text-dark-400">Select a report type and click Generate to create an AI report</p>
        </GlassCard>
      )}
    </div>
  );
}
