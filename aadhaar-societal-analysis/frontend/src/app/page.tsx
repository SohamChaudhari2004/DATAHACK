"use client";

import React, { useState } from "react";
import { useQuery } from "@tanstack/react-query";
import { Sidebar, Header } from "@/components/layout/Navigation";
import { KPICard } from "@/components/ui/KPICard";
import { Card, CardHeader, CardTitle, CardContent } from "@/components/ui/Card";
import { LoadingSpinner, KPICardSkeleton, ChartSkeleton } from "@/components/ui/Loading";
import { BarChart } from "@/components/charts/BarChart";
import { DonutChart } from "@/components/charts/PieChart";
import { dashboardApi, analyticsApi, insightsApi } from "@/lib/api";
import {
  Users,
  Fingerprint,
  UserCheck,
  MapPin,
  Building2,
  Calendar,
  TrendingUp,
  AlertTriangle,
} from "lucide-react";

export default function DashboardPage() {
  const [sidebarOpen, setSidebarOpen] = useState(false);

  // Fetch dashboard data
  const { data: kpis, isLoading: kpisLoading } = useQuery({
    queryKey: ["dashboard-kpis"],
    queryFn: dashboardApi.getKPIs,
  });

  const { data: summary, isLoading: summaryLoading } = useQuery({
    queryKey: ["dashboard-summary"],
    queryFn: dashboardApi.getSummary,
  });

  const { data: rankings, isLoading: rankingsLoading } = useQuery({
    queryKey: ["state-rankings"],
    queryFn: analyticsApi.getStateRankings,
  });

  const { data: autoInsights, isLoading: insightsLoading } = useQuery({
    queryKey: ["auto-insights"],
    queryFn: insightsApi.getAutoInsights,
  });

  const isLoading = kpisLoading || summaryLoading;

  // Prepare chart data
  const ageDistributionData = summary
    ? [
        { name: "Age 0-5", value: summary.enrollment_by_age.age_0_5, color: "#3b82f6" },
        { name: "Age 5-17", value: summary.enrollment_by_age.age_5_17, color: "#10b981" },
        { name: "Age 18+", value: summary.enrollment_by_age.age_18_plus, color: "#f59e0b" },
      ]
    : [];

  const topStatesData = rankings
    ? rankings.rankings.slice(0, 10).map((r) => ({
        state: r.state,
        enrollment: r.total_enrollment,
      }))
    : [];

  return (
    <div className="min-h-screen bg-gray-950">
      <Sidebar isOpen={sidebarOpen} onClose={() => setSidebarOpen(false)} />
      
      <div className="lg:ml-64">
        <Header onMenuClick={() => setSidebarOpen(true)} />
        
        <main className="p-6">
          {/* Hero Section */}
          <div className="mb-8">
            <h1 className="text-3xl font-bold gradient-text mb-2">
              Aadhaar Societal Trends Dashboard
            </h1>
            <p className="text-gray-400">
              Unlocking insights for digital inclusion and policy decisions
            </p>
            {kpis && (
              <p className="text-sm text-gray-500 mt-1">
                Data Period: {kpis.date_range.start} to {kpis.date_range.end}
              </p>
            )}
          </div>

          {/* KPI Cards */}
          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4 mb-8">
            {isLoading ? (
              <>
                <KPICardSkeleton />
                <KPICardSkeleton />
                <KPICardSkeleton />
                <KPICardSkeleton />
              </>
            ) : (
              <>
                <KPICard
                  title="Total Enrollments"
                  value={kpis?.total_enrollments || 0}
                  icon={Users}
                  color="blue"
                  subtitle="All age groups"
                />
                <KPICard
                  title="Biometric Verifications"
                  value={kpis?.total_biometric_verifications || 0}
                  icon={Fingerprint}
                  color="green"
                  subtitle="Identity verification"
                />
                <KPICard
                  title="Demographic Verifications"
                  value={kpis?.total_demographic_verifications || 0}
                  icon={UserCheck}
                  color="purple"
                  subtitle="Data validation"
                />
                <KPICard
                  title="Avg Daily Enrollment"
                  value={Math.round(kpis?.avg_daily_enrollments || 0)}
                  icon={TrendingUp}
                  color="orange"
                  subtitle="Per day average"
                />
              </>
            )}
          </div>

          {/* Secondary KPIs */}
          <div className="grid grid-cols-1 sm:grid-cols-3 gap-4 mb-8">
            {isLoading ? (
              <>
                <KPICardSkeleton />
                <KPICardSkeleton />
                <KPICardSkeleton />
              </>
            ) : (
              <>
                <KPICard
                  title="States Covered"
                  value={kpis?.total_states || 0}
                  icon={MapPin}
                  color="pink"
                />
                <KPICard
                  title="Districts Covered"
                  value={kpis?.total_districts || 0}
                  icon={Building2}
                  color="blue"
                />
                <KPICard
                  title="PIN Codes"
                  value={kpis?.total_pincodes || 0}
                  icon={Calendar}
                  color="green"
                />
              </>
            )}
          </div>

          {/* Charts Row */}
          <div className="grid grid-cols-1 lg:grid-cols-2 gap-6 mb-8">
            {summaryLoading ? (
              <>
                <ChartSkeleton />
                <ChartSkeleton />
              </>
            ) : (
              <>
                <DonutChart
                  data={ageDistributionData}
                  title="Enrollment by Age Group"
                  height={320}
                />
                {topStatesData.length > 0 && (
                  <BarChart
                    data={topStatesData}
                    xKey="state"
                    yKey="enrollment"
                    title="Top 10 States by Enrollment"
                    color="#3b82f6"
                    height={320}
                  />
                )}
              </>
            )}
          </div>

          {/* AI Insights Section */}
          <div className="grid grid-cols-1 lg:grid-cols-3 gap-6 mb-8">
            {/* Key Findings */}
            <Card className="lg:col-span-2">
              <CardHeader>
                <CardTitle className="flex items-center gap-2">
                  <AlertTriangle className="w-5 h-5 text-amber-400" />
                  Key Findings
                </CardTitle>
              </CardHeader>
              <CardContent>
                {insightsLoading ? (
                  <LoadingSpinner />
                ) : (
                  <ul className="space-y-3">
                    {autoInsights?.key_findings.map((finding, index) => (
                      <li
                        key={index}
                        className="flex items-start gap-3 p-3 rounded-lg bg-white/5 border border-white/10"
                      >
                        <span className="flex-shrink-0 w-6 h-6 rounded-full bg-blue-500/20 text-blue-400 text-sm font-medium flex items-center justify-center">
                          {index + 1}
                        </span>
                        <span className="text-gray-300 text-sm">{finding}</span>
                      </li>
                    ))}
                  </ul>
                )}
              </CardContent>
            </Card>

            {/* Top/Bottom States */}
            <Card>
              <CardHeader>
                <CardTitle>State Performance</CardTitle>
              </CardHeader>
              <CardContent>
                {summaryLoading ? (
                  <LoadingSpinner />
                ) : (
                  <div className="space-y-4">
                    <div>
                      <h4 className="text-xs font-medium text-gray-400 uppercase mb-2">Top Performers</h4>
                      <ul className="space-y-2">
                        {summary?.top_states.slice(0, 5).map((state, index) => (
                          <li
                            key={state.state}
                            className="flex items-center justify-between text-sm"
                          >
                            <span className="flex items-center gap-2">
                              <span className="w-5 h-5 rounded bg-green-500/20 text-green-400 text-xs flex items-center justify-center">
                                {index + 1}
                              </span>
                              <span className="text-gray-300">{state.state}</span>
                            </span>
                            <span className="text-green-400 font-medium">
                              {(state.total / 1000).toFixed(1)}K
                            </span>
                          </li>
                        ))}
                      </ul>
                    </div>
                    <div className="border-t border-white/10 pt-4">
                      <h4 className="text-xs font-medium text-gray-400 uppercase mb-2">Needs Attention</h4>
                      <ul className="space-y-2">
                        {summary?.bottom_states.slice(0, 5).map((state, index) => (
                          <li
                            key={state.state}
                            className="flex items-center justify-between text-sm"
                          >
                            <span className="flex items-center gap-2">
                              <span className="w-5 h-5 rounded bg-red-500/20 text-red-400 text-xs flex items-center justify-center">
                                {index + 1}
                              </span>
                              <span className="text-gray-300">{state.state}</span>
                            </span>
                            <span className="text-red-400 font-medium">
                              {(state.total / 1000).toFixed(1)}K
                            </span>
                          </li>
                        ))}
                      </ul>
                    </div>
                  </div>
                )}
              </CardContent>
            </Card>
          </div>

          {/* Executive Summary */}
          {autoInsights?.executive_summary && (
            <Card className="mb-8">
              <CardHeader>
                <CardTitle>Executive Summary</CardTitle>
              </CardHeader>
              <CardContent>
                <p className="text-gray-300 leading-relaxed">
                  {autoInsights.executive_summary}
                </p>
              </CardContent>
            </Card>
          )}

          {/* Recommendations Preview */}
          {autoInsights?.recommendations && autoInsights.recommendations.length > 0 && (
            <Card>
              <CardHeader>
                <CardTitle className="flex items-center gap-2">
                  <TrendingUp className="w-5 h-5 text-emerald-400" />
                  Policy Recommendations
                </CardTitle>
              </CardHeader>
              <CardContent>
                <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
                  {autoInsights.recommendations.slice(0, 3).map((rec, index) => (
                    <div
                      key={index}
                      className="p-4 rounded-xl bg-gradient-to-br from-emerald-500/10 to-blue-500/10 border border-emerald-500/20"
                    >
                      <div className="flex items-center gap-2 mb-2">
                        <span className="w-6 h-6 rounded-full bg-emerald-500/20 text-emerald-400 text-sm font-medium flex items-center justify-center">
                          {index + 1}
                        </span>
                        <span className="text-xs text-emerald-400 font-medium uppercase">Recommendation</span>
                      </div>
                      <p className="text-gray-300 text-sm">{rec}</p>
                    </div>
                  ))}
                </div>
              </CardContent>
            </Card>
          )}
        </main>
      </div>
    </div>
  );
}
