"use client";

import React, { useState } from "react";
import { useQuery } from "@tanstack/react-query";
import { Sidebar, Header } from "@/components/layout/Navigation";
import { Card, CardHeader, CardTitle, CardContent, CardDescription } from "@/components/ui/Card";
import { LoadingSpinner, ChartSkeleton } from "@/components/ui/Loading";
import { LineChart } from "@/components/charts/LineChart";
import { BarChart } from "@/components/charts/BarChart";
import { temporalApi } from "@/lib/api";
import { formatNumber } from "@/lib/utils";
import { Clock, TrendingUp, TrendingDown, Calendar, BarChart3 } from "lucide-react";

export default function TemporalPage() {
  const [sidebarOpen, setSidebarOpen] = useState(false);

  const { data: dailyTrends, isLoading: trendsLoading } = useQuery({
    queryKey: ["daily-trends"],
    queryFn: () => temporalApi.getDailyTrends(),
  });

  const { data: weeklyPatterns, isLoading: weeklyLoading } = useQuery({
    queryKey: ["weekly-patterns"],
    queryFn: () => temporalApi.getWeeklyPatterns(),
  });

  const { data: summary, isLoading: summaryLoading } = useQuery({
    queryKey: ["temporal-summary"],
    queryFn: temporalApi.getSummary,
  });

  const dailyChartData = dailyTrends?.daily_trends.map((d) => ({
    date: d.date,
    enrollment: d.total_enrollment,
    "Age 0-5": d.age_0_5,
    "Age 5-17": d.age_5_17,
    "Age 18+": d.age_18_plus,
  })) || [];

  const weeklyChartData = weeklyPatterns?.weekly_patterns.map((w) => ({
    day: w.day_of_week,
    total: w.total_enrollment,
    average: w.average_enrollment,
  })) || [];

  return (
    <div className="min-h-screen bg-gray-950">
      <Sidebar isOpen={sidebarOpen} onClose={() => setSidebarOpen(false)} />
      
      <div className="lg:ml-64">
        <Header onMenuClick={() => setSidebarOpen(true)} />
        
        <main className="p-6">
          {/* Page Header */}
          <div className="mb-8">
            <h1 className="text-3xl font-bold gradient-text mb-2">
              Temporal Analysis
            </h1>
            <p className="text-gray-400">
              Time-based patterns and enrollment trends
            </p>
          </div>

          {/* Summary Stats */}
          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4 mb-8">
            {summaryLoading ? (
              <>
                <Card><CardContent className="py-8"><LoadingSpinner /></CardContent></Card>
                <Card><CardContent className="py-8"><LoadingSpinner /></CardContent></Card>
                <Card><CardContent className="py-8"><LoadingSpinner /></CardContent></Card>
                <Card><CardContent className="py-8"><LoadingSpinner /></CardContent></Card>
              </>
            ) : (
              <>
                <Card>
                  <CardContent className="pt-6">
                    <div className="flex items-center gap-3">
                      <div className="p-2 rounded-lg bg-blue-500/20">
                        <Calendar className="w-5 h-5 text-blue-400" />
                      </div>
                      <div>
                        <p className="text-gray-400 text-xs">Total Days</p>
                        <p className="text-2xl font-bold text-white">{summary?.total_days || 0}</p>
                      </div>
                    </div>
                  </CardContent>
                </Card>

                <Card>
                  <CardContent className="pt-6">
                    <div className="flex items-center gap-3">
                      <div className="p-2 rounded-lg bg-green-500/20">
                        <TrendingUp className="w-5 h-5 text-green-400" />
                      </div>
                      <div>
                        <p className="text-gray-400 text-xs">Avg Daily</p>
                        <p className="text-2xl font-bold text-white">
                          {formatNumber(Math.round(summary?.average_daily || 0))}
                        </p>
                      </div>
                    </div>
                  </CardContent>
                </Card>

                <Card>
                  <CardContent className="pt-6">
                    <div className="flex items-center gap-3">
                      <div className="p-2 rounded-lg bg-purple-500/20">
                        <TrendingUp className="w-5 h-5 text-purple-400" />
                      </div>
                      <div>
                        <p className="text-gray-400 text-xs">Peak Day</p>
                        <p className="text-lg font-bold text-white">{summary?.peak_day?.date || "N/A"}</p>
                        <p className="text-xs text-purple-400">
                          {formatNumber(summary?.peak_day?.enrollment || 0)}
                        </p>
                      </div>
                    </div>
                  </CardContent>
                </Card>

                <Card>
                  <CardContent className="pt-6">
                    <div className="flex items-center gap-3">
                      <div className={`p-2 rounded-lg ${
                        summary?.trend_direction === "increasing" ? "bg-green-500/20" : "bg-red-500/20"
                      }`}>
                        {summary?.trend_direction === "increasing" ? (
                          <TrendingUp className="w-5 h-5 text-green-400" />
                        ) : (
                          <TrendingDown className="w-5 h-5 text-red-400" />
                        )}
                      </div>
                      <div>
                        <p className="text-gray-400 text-xs">Trend</p>
                        <p className={`text-lg font-bold capitalize ${
                          summary?.trend_direction === "increasing" ? "text-green-400" : "text-red-400"
                        }`}>
                          {summary?.trend_direction || "Unknown"}
                        </p>
                      </div>
                    </div>
                  </CardContent>
                </Card>
              </>
            )}
          </div>

          {/* Daily Trends Chart */}
          <div className="mb-8">
            {trendsLoading ? (
              <ChartSkeleton />
            ) : (
              <LineChart
                data={dailyChartData}
                xKey="date"
                yKey="enrollment"
                title="Daily Enrollment Trend"
                color="#3b82f6"
                height={350}
                showArea={true}
              />
            )}
          </div>

          {/* Weekly Patterns */}
          <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
            {weeklyLoading ? (
              <>
                <ChartSkeleton />
                <ChartSkeleton />
              </>
            ) : (
              <>
                <BarChart
                  data={weeklyChartData}
                  xKey="day"
                  yKey="total"
                  title="Total Enrollment by Day of Week"
                  color="#10b981"
                  height={300}
                />

                <Card>
                  <CardHeader>
                    <CardTitle className="flex items-center gap-2">
                      <BarChart3 className="w-5 h-5 text-purple-400" />
                      Weekly Pattern Insights
                    </CardTitle>
                  </CardHeader>
                  <CardContent>
                    <div className="space-y-3">
                      {weeklyPatterns?.weekly_patterns.map((pattern) => {
                        const maxTotal = Math.max(...(weeklyPatterns?.weekly_patterns.map(p => p.total_enrollment) || [1]));
                        const percentage = (pattern.total_enrollment / maxTotal) * 100;
                        
                        return (
                          <div key={pattern.day_of_week} className="space-y-1">
                            <div className="flex items-center justify-between text-sm">
                              <span className="text-gray-300">{pattern.day_of_week}</span>
                              <span className="text-gray-400">
                                {formatNumber(pattern.total_enrollment)}
                              </span>
                            </div>
                            <div className="h-2 bg-gray-800 rounded-full overflow-hidden">
                              <div
                                className="h-full bg-gradient-to-r from-blue-500 to-purple-500 rounded-full transition-all duration-500"
                                style={{ width: `${percentage}%` }}
                              />
                            </div>
                          </div>
                        );
                      })}
                    </div>
                  </CardContent>
                </Card>
              </>
            )}
          </div>
        </main>
      </div>
    </div>
  );
}
