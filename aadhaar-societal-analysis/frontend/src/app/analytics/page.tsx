"use client";

import React, { useState } from "react";
import { useQuery } from "@tanstack/react-query";
import { Sidebar, Header } from "@/components/layout/Navigation";
import { Card, CardHeader, CardTitle, CardContent, CardDescription } from "@/components/ui/Card";
import { LoadingSpinner, ChartSkeleton } from "@/components/ui/Loading";
import { BarChart, StackedBarChart } from "@/components/charts/BarChart";
import { analyticsApi } from "@/lib/api";
import { formatNumber, getRiskColor } from "@/lib/utils";
import { TrendingDown, TrendingUp, AlertTriangle, BarChart3 } from "lucide-react";

export default function AnalyticsPage() {
  const [sidebarOpen, setSidebarOpen] = useState(false);

  const { data: digitalDivide, isLoading: divideLoading } = useQuery({
    queryKey: ["digital-divide"],
    queryFn: analyticsApi.getDigitalDivide,
  });

  const { data: vulnerability, isLoading: vulnLoading } = useQuery({
    queryKey: ["vulnerability-index"],
    queryFn: () => analyticsApi.getVulnerabilityIndex(20),
  });

  const { data: ageDistribution, isLoading: ageLoading } = useQuery({
    queryKey: ["age-distribution"],
    queryFn: analyticsApi.getAgeDistribution,
  });

  // Prepare chart data
  const divideChartData = digitalDivide?.state_wise_data.slice(0, 15).map((d) => ({
    state: d.state,
    gap_percentage: Math.abs(d.gap_percentage),
    urban: d.urban_enrollment,
    rural: d.rural_enrollment,
  })) || [];

  const ageChartData = ageDistribution?.data.slice(0, 15).map((d) => ({
    state: d.state,
    "0-5 Years": d.age_0_5,
    "5-17 Years": d.age_5_17,
    "18+ Years": d.age_18_plus,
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
              Analytics & Equity Analysis
            </h1>
            <p className="text-gray-400">
              Digital divide, vulnerability assessment, and demographic patterns
            </p>
          </div>

          {/* Digital Divide Section */}
          <div className="mb-8">
            <div className="flex items-center gap-3 mb-4">
              <div className="p-2 rounded-lg bg-blue-500/20">
                <TrendingDown className="w-5 h-5 text-blue-400" />
              </div>
              <div>
                <h2 className="text-xl font-semibold text-white">Digital Divide Analysis</h2>
                <p className="text-sm text-gray-400">Urban vs Rural enrollment gaps by state</p>
              </div>
            </div>

            {divideLoading ? (
              <ChartSkeleton />
            ) : (
              <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
                {/* National Gap Card */}
                <Card className="lg:col-span-1">
                  <CardHeader>
                    <CardTitle>National Overview</CardTitle>
                  </CardHeader>
                  <CardContent>
                    <div className="text-center py-4">
                      <div className="text-5xl font-bold text-blue-400 mb-2">
                        {Math.abs(digitalDivide?.national_gap_percentage || 0).toFixed(1)}%
                      </div>
                      <p className="text-gray-400 text-sm mb-4">
                        {(digitalDivide?.national_gap_percentage || 0) > 0 
                          ? "Urban areas lead enrollment" 
                          : "Rural areas lead enrollment"}
                      </p>
                    </div>

                    <div className="space-y-4 mt-4">
                      <div>
                        <h4 className="text-xs font-medium text-gray-400 uppercase mb-2 flex items-center gap-2">
                          <TrendingUp className="w-4 h-4 text-green-400" />
                          Most Equitable States
                        </h4>
                        <ul className="space-y-1">
                          {digitalDivide?.most_equitable_states.slice(0, 5).map((state) => (
                            <li key={state} className="text-sm text-green-300 flex items-center gap-2">
                              <span className="w-2 h-2 rounded-full bg-green-400" />
                              {state}
                            </li>
                          ))}
                        </ul>
                      </div>

                      <div>
                        <h4 className="text-xs font-medium text-gray-400 uppercase mb-2 flex items-center gap-2">
                          <TrendingDown className="w-4 h-4 text-red-400" />
                          Widest Gap States
                        </h4>
                        <ul className="space-y-1">
                          {digitalDivide?.least_equitable_states.slice(0, 5).map((state) => (
                            <li key={state} className="text-sm text-red-300 flex items-center gap-2">
                              <span className="w-2 h-2 rounded-full bg-red-400" />
                              {state}
                            </li>
                          ))}
                        </ul>
                      </div>
                    </div>
                  </CardContent>
                </Card>

                {/* Gap Chart */}
                <div className="lg:col-span-2">
                  <BarChart
                    data={divideChartData}
                    xKey="state"
                    yKey="gap_percentage"
                    title="Urban-Rural Gap by State (%)"
                    color="#f59e0b"
                    height={380}
                  />
                </div>
              </div>
            )}
          </div>

          {/* Vulnerability Index Section */}
          <div className="mb-8">
            <div className="flex items-center gap-3 mb-4">
              <div className="p-2 rounded-lg bg-red-500/20">
                <AlertTriangle className="w-5 h-5 text-red-400" />
              </div>
              <div>
                <h2 className="text-xl font-semibold text-white">Vulnerability Index</h2>
                <p className="text-sm text-gray-400">Districts requiring priority intervention</p>
              </div>
            </div>

            {vulnLoading ? (
              <ChartSkeleton />
            ) : (
              <Card>
                <CardHeader>
                  <CardTitle>Top Vulnerable Districts</CardTitle>
                  <CardDescription>
                    {vulnerability?.methodology}
                  </CardDescription>
                </CardHeader>
                <CardContent>
                  <div className="overflow-x-auto">
                    <table className="w-full">
                      <thead>
                        <tr className="border-b border-white/10">
                          <th className="text-left py-3 px-4 text-xs font-medium text-gray-400 uppercase">Rank</th>
                          <th className="text-left py-3 px-4 text-xs font-medium text-gray-400 uppercase">District</th>
                          <th className="text-left py-3 px-4 text-xs font-medium text-gray-400 uppercase">State</th>
                          <th className="text-right py-3 px-4 text-xs font-medium text-gray-400 uppercase">Score</th>
                          <th className="text-right py-3 px-4 text-xs font-medium text-gray-400 uppercase">Enrollment</th>
                          <th className="text-right py-3 px-4 text-xs font-medium text-gray-400 uppercase">Rate Proxy</th>
                        </tr>
                      </thead>
                      <tbody>
                        {vulnerability?.top_vulnerable_districts.map((district, index) => (
                          <tr key={`${district.state}-${district.district}`} className="border-b border-white/5 hover:bg-white/5">
                            <td className="py-3 px-4">
                              <span className={`w-6 h-6 rounded-full flex items-center justify-center text-xs font-medium ${
                                index < 5 ? "bg-red-500/20 text-red-400" : 
                                index < 10 ? "bg-orange-500/20 text-orange-400" : 
                                "bg-yellow-500/20 text-yellow-400"
                              }`}>
                                {index + 1}
                              </span>
                            </td>
                            <td className="py-3 px-4 text-white font-medium">{district.district}</td>
                            <td className="py-3 px-4 text-gray-400">{district.state}</td>
                            <td className="py-3 px-4 text-right">
                              <span className={`px-2 py-1 rounded text-xs font-medium ${
                                district.vulnerability_score > 0.8 ? "bg-red-500/20 text-red-400" :
                                district.vulnerability_score > 0.6 ? "bg-orange-500/20 text-orange-400" :
                                "bg-yellow-500/20 text-yellow-400"
                              }`}>
                                {(district.vulnerability_score * 100).toFixed(1)}%
                              </span>
                            </td>
                            <td className="py-3 px-4 text-right text-gray-300">{formatNumber(district.total_enrollment)}</td>
                            <td className="py-3 px-4 text-right text-gray-400">{district.enrollment_rate_proxy.toFixed(1)}</td>
                          </tr>
                        ))}
                      </tbody>
                    </table>
                  </div>
                </CardContent>
              </Card>
            )}
          </div>

          {/* Age Distribution Section */}
          <div className="mb-8">
            <div className="flex items-center gap-3 mb-4">
              <div className="p-2 rounded-lg bg-purple-500/20">
                <BarChart3 className="w-5 h-5 text-purple-400" />
              </div>
              <div>
                <h2 className="text-xl font-semibold text-white">Age Group Distribution</h2>
                <p className="text-sm text-gray-400">Enrollment patterns across age demographics</p>
              </div>
            </div>

            {ageLoading ? (
              <ChartSkeleton />
            ) : (
              <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
                {/* National Totals */}
                <Card>
                  <CardHeader>
                    <CardTitle>National Totals</CardTitle>
                  </CardHeader>
                  <CardContent>
                    <div className="space-y-4">
                      <div className="flex items-center justify-between p-3 rounded-lg bg-blue-500/10 border border-blue-500/20">
                        <span className="text-gray-300">Age 0-5</span>
                        <span className="text-blue-400 font-semibold">
                          {formatNumber(ageDistribution?.national_totals.age_0_5 || 0)}
                        </span>
                      </div>
                      <div className="flex items-center justify-between p-3 rounded-lg bg-green-500/10 border border-green-500/20">
                        <span className="text-gray-300">Age 5-17</span>
                        <span className="text-green-400 font-semibold">
                          {formatNumber(ageDistribution?.national_totals.age_5_17 || 0)}
                        </span>
                      </div>
                      <div className="flex items-center justify-between p-3 rounded-lg bg-orange-500/10 border border-orange-500/20">
                        <span className="text-gray-300">Age 18+</span>
                        <span className="text-orange-400 font-semibold">
                          {formatNumber(ageDistribution?.national_totals.age_18_plus || 0)}
                        </span>
                      </div>
                      <div className="flex items-center justify-between p-4 rounded-lg bg-gradient-to-r from-blue-500/20 to-purple-500/20 border border-purple-500/20">
                        <span className="text-white font-medium">Total</span>
                        <span className="text-purple-400 font-bold text-lg">
                          {formatNumber(ageDistribution?.national_totals.total || 0)}
                        </span>
                      </div>
                    </div>
                  </CardContent>
                </Card>

                {/* Stacked Bar Chart */}
                <div className="lg:col-span-2">
                  <StackedBarChart
                    data={ageChartData}
                    xKey="state"
                    bars={[
                      { key: "0-5 Years", color: "#3b82f6", name: "Age 0-5" },
                      { key: "5-17 Years", color: "#10b981", name: "Age 5-17" },
                      { key: "18+ Years", color: "#f59e0b", name: "Age 18+" },
                    ]}
                    title="Age Distribution by State (Top 15)"
                    height={380}
                  />
                </div>
              </div>
            )}
          </div>
        </main>
      </div>
    </div>
  );
}
