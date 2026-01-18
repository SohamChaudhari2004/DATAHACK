"use client";

import React, { useState } from "react";
import { useQuery } from "@tanstack/react-query";
import { Sidebar, Header } from "@/components/layout/Navigation";
import { Card, CardHeader, CardTitle, CardContent, CardDescription } from "@/components/ui/Card";
import { LoadingSpinner, ChartSkeleton } from "@/components/ui/Loading";
import { LineChart } from "@/components/charts/LineChart";
import { forecastApi } from "@/lib/api";
import { formatNumber, getRiskColor } from "@/lib/utils";
import { TrendingUp, AlertTriangle, Target, ArrowRight } from "lucide-react";

export default function ForecastPage() {
  const [sidebarOpen, setSidebarOpen] = useState(false);
  const [forecastPeriods, setForecastPeriods] = useState(30);

  const { data: forecast, isLoading: forecastLoading } = useQuery({
    queryKey: ["enrollment-forecast", forecastPeriods],
    queryFn: () => forecastApi.getEnrollmentForecast(forecastPeriods),
  });

  const { data: atRisk, isLoading: riskLoading } = useQuery({
    queryKey: ["at-risk-districts"],
    queryFn: () => forecastApi.getAtRiskDistricts(25),
  });

  // Prepare chart data
  const forecastChartData = [
    ...(forecast?.historical_data.map((d) => ({
      date: d.date,
      value: d.value,
      type: "Historical",
    })) || []),
    ...(forecast?.forecasts.map((f) => ({
      date: f.date,
      value: f.predicted_value,
      lower: f.lower_bound,
      upper: f.upper_bound,
      type: "Forecast",
    })) || []),
  ];

  return (
    <div className="min-h-screen bg-gray-950">
      <Sidebar isOpen={sidebarOpen} onClose={() => setSidebarOpen(false)} />
      
      <div className="lg:ml-64">
        <Header onMenuClick={() => setSidebarOpen(true)} />
        
        <main className="p-6">
          {/* Page Header */}
          <div className="mb-8">
            <h1 className="text-3xl font-bold gradient-text mb-2">
              Enrollment Forecasting
            </h1>
            <p className="text-gray-400">
              Predictive insights and at-risk district identification
            </p>
          </div>

          {/* Forecast Controls */}
          <div className="mb-6 flex items-center gap-4">
            <span className="text-gray-400 text-sm">Forecast Period:</span>
            <div className="flex gap-2">
              {[7, 14, 30, 60].map((days) => (
                <button
                  key={days}
                  onClick={() => setForecastPeriods(days)}
                  className={`px-4 py-2 rounded-lg text-sm font-medium transition-all ${
                    forecastPeriods === days
                      ? "bg-blue-500 text-white"
                      : "bg-white/5 text-gray-400 hover:bg-white/10"
                  }`}
                >
                  {days} Days
                </button>
              ))}
            </div>
          </div>

          {/* Forecast Chart */}
          <div className="mb-8">
            {forecastLoading ? (
              <ChartSkeleton />
            ) : (
              <Card>
                <CardHeader>
                  <CardTitle className="flex items-center gap-2">
                    <TrendingUp className="w-5 h-5 text-blue-400" />
                    Enrollment Forecast ({forecastPeriods} Days)
                  </CardTitle>
                  <CardDescription>
                    Model: {forecast?.model_info?.model || "Loading..."} | 
                    Confidence: {forecast?.model_info?.confidence_interval || "95%"}
                  </CardDescription>
                </CardHeader>
                <CardContent>
                  <div className="h-[400px]">
                    {forecastChartData.length > 0 && (
                      <LineChart
                        data={forecastChartData}
                        xKey="date"
                        yKey="value"
                        color="#3b82f6"
                        height={380}
                        showArea={true}
                      />
                    )}
                  </div>
                </CardContent>
              </Card>
            )}
          </div>

          {/* Forecast Summary & At-Risk Districts */}
          <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
            {/* Forecast Summary */}
            <Card>
              <CardHeader>
                <CardTitle className="flex items-center gap-2">
                  <Target className="w-5 h-5 text-purple-400" />
                  Forecast Summary
                </CardTitle>
              </CardHeader>
              <CardContent>
                {forecastLoading ? (
                  <LoadingSpinner />
                ) : (
                  <div className="space-y-4">
                    {forecast?.forecasts.slice(0, 5).map((f, index) => (
                      <div
                        key={f.date}
                        className="flex items-center justify-between p-3 rounded-lg bg-white/5 border border-white/10"
                      >
                        <div>
                          <p className="text-white text-sm font-medium">
                            Day {index + 1}
                          </p>
                          <p className="text-gray-400 text-xs">{f.date}</p>
                        </div>
                        <div className="text-right">
                          <p className="text-blue-400 font-semibold">
                            {formatNumber(Math.round(f.predicted_value))}
                          </p>
                          <p className="text-gray-500 text-xs">
                            ±{formatNumber(Math.round((f.upper_bound - f.lower_bound) / 2))}
                          </p>
                        </div>
                      </div>
                    ))}

                    {forecast && forecast.forecasts.length > 5 && (
                      <div className="text-center py-2">
                        <span className="text-gray-500 text-xs">
                          + {forecast.forecasts.length - 5} more days
                        </span>
                      </div>
                    )}
                  </div>
                )}
              </CardContent>
            </Card>

            {/* At-Risk Districts */}
            <Card className="lg:col-span-2">
              <CardHeader>
                <CardTitle className="flex items-center gap-2">
                  <AlertTriangle className="w-5 h-5 text-amber-400" />
                  At-Risk Districts
                </CardTitle>
                <CardDescription>
                  {atRisk?.methodology}
                </CardDescription>
              </CardHeader>
              <CardContent>
                {riskLoading ? (
                  <LoadingSpinner />
                ) : (
                  <div className="overflow-x-auto">
                    <table className="w-full">
                      <thead>
                        <tr className="border-b border-white/10">
                          <th className="text-left py-3 px-2 text-xs font-medium text-gray-400 uppercase">District</th>
                          <th className="text-left py-3 px-2 text-xs font-medium text-gray-400 uppercase">State</th>
                          <th className="text-right py-3 px-2 text-xs font-medium text-gray-400 uppercase">Current</th>
                          <th className="text-center py-3 px-2 text-xs font-medium text-gray-400 uppercase"></th>
                          <th className="text-right py-3 px-2 text-xs font-medium text-gray-400 uppercase">Predicted</th>
                          <th className="text-center py-3 px-2 text-xs font-medium text-gray-400 uppercase">Risk</th>
                        </tr>
                      </thead>
                      <tbody>
                        {atRisk?.at_risk_districts.slice(0, 10).map((district) => (
                          <tr
                            key={`${district.state}-${district.district}`}
                            className="border-b border-white/5 hover:bg-white/5"
                          >
                            <td className="py-3 px-2 text-white text-sm font-medium">
                              {district.district}
                            </td>
                            <td className="py-3 px-2 text-gray-400 text-sm">
                              {district.state}
                            </td>
                            <td className="py-3 px-2 text-right text-gray-300 text-sm">
                              {formatNumber(district.current_enrollment)}
                            </td>
                            <td className="py-3 px-2 text-center">
                              <ArrowRight className="w-4 h-4 text-gray-500 mx-auto" />
                            </td>
                            <td className="py-3 px-2 text-right text-blue-400 text-sm">
                              {formatNumber(district.predicted_enrollment)}
                            </td>
                            <td className="py-3 px-2 text-center">
                              <span
                                className="px-2 py-1 rounded text-xs font-medium"
                                style={{
                                  backgroundColor: `${getRiskColor(district.risk_level)}20`,
                                  color: getRiskColor(district.risk_level),
                                }}
                              >
                                {district.risk_level}
                              </span>
                            </td>
                          </tr>
                        ))}
                      </tbody>
                    </table>

                    {atRisk && atRisk.total_at_risk > 10 && (
                      <div className="text-center py-4">
                        <span className="text-gray-500 text-sm">
                          Showing 10 of {atRisk.total_at_risk} at-risk districts
                        </span>
                      </div>
                    )}
                  </div>
                )}
              </CardContent>
            </Card>
          </div>
        </main>
      </div>
    </div>
  );
}
