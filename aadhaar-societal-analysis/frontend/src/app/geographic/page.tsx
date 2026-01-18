"use client";

import React, { useState } from "react";
import { useQuery } from "@tanstack/react-query";
import { Sidebar, Header } from "@/components/layout/Navigation";
import { Card, CardHeader, CardTitle, CardContent, CardDescription } from "@/components/ui/Card";
import { LoadingSpinner, ChartSkeleton } from "@/components/ui/Loading";
import { BarChart } from "@/components/charts/BarChart";
import { geographicApi } from "@/lib/api";
import { formatNumber } from "@/lib/utils";
import { Map, TrendingUp, TrendingDown, Building2 } from "lucide-react";

export default function GeographicPage() {
  const [sidebarOpen, setSidebarOpen] = useState(false);
  const [selectedState, setSelectedState] = useState<string | null>(null);

  const { data: stateData, isLoading: statesLoading } = useQuery({
    queryKey: ["state-enrollment"],
    queryFn: geographicApi.getStateEnrollment,
  });

  const { data: districtData, isLoading: districtsLoading } = useQuery({
    queryKey: ["district-enrollment", selectedState],
    queryFn: () => geographicApi.getDistrictEnrollment(selectedState || undefined),
    enabled: true,
  });

  const { data: hotspots, isLoading: hotspotsLoading } = useQuery({
    queryKey: ["hotspots"],
    queryFn: () => geographicApi.getHotspots(15),
  });

  const stateChartData = stateData?.data.slice(0, 20).map((s) => ({
    state: s.state,
    enrollment: s.total_enrollment,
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
              Geographic Analysis
            </h1>
            <p className="text-gray-400">
              State and district-level enrollment patterns and hotspots
            </p>
          </div>

          {/* State Overview */}
          <div className="grid grid-cols-1 lg:grid-cols-3 gap-6 mb-8">
            {/* State List */}
            <Card className="lg:col-span-1 max-h-[500px] overflow-hidden flex flex-col">
              <CardHeader>
                <CardTitle className="flex items-center gap-2">
                  <Building2 className="w-5 h-5 text-blue-400" />
                  States Overview
                </CardTitle>
                <CardDescription>Click to view districts</CardDescription>
              </CardHeader>
              <CardContent className="overflow-y-auto flex-1">
                {statesLoading ? (
                  <LoadingSpinner />
                ) : (
                  <div className="space-y-2">
                    {stateData?.data.map((state, index) => (
                      <button
                        key={state.state}
                        onClick={() => setSelectedState(state.state === selectedState ? null : state.state)}
                        className={`w-full text-left p-3 rounded-lg transition-all ${
                          selectedState === state.state
                            ? "bg-blue-500/20 border border-blue-500/30"
                            : "bg-white/5 border border-white/10 hover:bg-white/10"
                        }`}
                      >
                        <div className="flex items-center justify-between">
                          <div className="flex items-center gap-2">
                            <span className="w-6 h-6 rounded bg-blue-500/20 text-blue-400 text-xs flex items-center justify-center font-medium">
                              {index + 1}
                            </span>
                            <span className="text-white text-sm font-medium truncate max-w-[120px]">
                              {state.state}
                            </span>
                          </div>
                          <span className="text-gray-400 text-xs">
                            {formatNumber(state.total_enrollment)}
                          </span>
                        </div>
                      </button>
                    ))}
                  </div>
                )}
              </CardContent>
            </Card>

            {/* State Chart */}
            <div className="lg:col-span-2">
              <BarChart
                data={stateChartData}
                xKey="state"
                yKey="enrollment"
                title="State-wise Enrollment (Top 20)"
                color="#3b82f6"
                height={460}
              />
            </div>
          </div>

          {/* Selected State Districts */}
          {selectedState && (
            <Card className="mb-8">
              <CardHeader>
                <CardTitle>Districts in {selectedState}</CardTitle>
              </CardHeader>
              <CardContent>
                {districtsLoading ? (
                  <LoadingSpinner />
                ) : (
                  <div className="grid grid-cols-2 sm:grid-cols-3 md:grid-cols-4 lg:grid-cols-6 gap-3">
                    {districtData?.data
                      .filter((d) => d.state === selectedState)
                      .slice(0, 24)
                      .map((district) => (
                        <div
                          key={district.district}
                          className="p-3 rounded-lg bg-white/5 border border-white/10 hover:bg-white/10 transition-all"
                        >
                          <div className="text-white text-sm font-medium truncate mb-1">
                            {district.district}
                          </div>
                          <div className="text-blue-400 text-xs">
                            {formatNumber(district.total_enrollment)}
                          </div>
                          <div className="text-gray-500 text-xs">
                            {district.pincode_count} pincodes
                          </div>
                        </div>
                      ))}
                  </div>
                )}
              </CardContent>
            </Card>
          )}

          {/* Hotspots & Coldspots */}
          <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
            {/* Hotspots */}
            <Card>
              <CardHeader>
                <CardTitle className="flex items-center gap-2">
                  <TrendingUp className="w-5 h-5 text-green-400" />
                  Enrollment Hotspots
                </CardTitle>
                <CardDescription>High enrollment density areas</CardDescription>
              </CardHeader>
              <CardContent>
                {hotspotsLoading ? (
                  <LoadingSpinner />
                ) : (
                  <div className="space-y-2">
                    {hotspots?.hotspots.slice(0, 10).map((spot, index) => (
                      <div
                        key={`${spot.state}-${spot.district}`}
                        className="flex items-center justify-between p-3 rounded-lg bg-green-500/10 border border-green-500/20"
                      >
                        <div className="flex items-center gap-3">
                          <span className="w-6 h-6 rounded-full bg-green-500/30 text-green-400 text-xs flex items-center justify-center font-medium">
                            {index + 1}
                          </span>
                          <div>
                            <div className="text-white text-sm font-medium">{spot.district}</div>
                            <div className="text-gray-400 text-xs">{spot.state}</div>
                          </div>
                        </div>
                        <div className="text-right">
                          <div className="text-green-400 text-sm font-medium">
                            {spot.enrollment_density.toFixed(1)}
                          </div>
                          <div className="text-gray-500 text-xs">density</div>
                        </div>
                      </div>
                    ))}
                  </div>
                )}
              </CardContent>
            </Card>

            {/* Coldspots */}
            <Card>
              <CardHeader>
                <CardTitle className="flex items-center gap-2">
                  <TrendingDown className="w-5 h-5 text-red-400" />
                  Enrollment Coldspots
                </CardTitle>
                <CardDescription>Low enrollment density areas requiring attention</CardDescription>
              </CardHeader>
              <CardContent>
                {hotspotsLoading ? (
                  <LoadingSpinner />
                ) : (
                  <div className="space-y-2">
                    {hotspots?.coldspots.slice(0, 10).map((spot, index) => (
                      <div
                        key={`${spot.state}-${spot.district}`}
                        className="flex items-center justify-between p-3 rounded-lg bg-red-500/10 border border-red-500/20"
                      >
                        <div className="flex items-center gap-3">
                          <span className="w-6 h-6 rounded-full bg-red-500/30 text-red-400 text-xs flex items-center justify-center font-medium">
                            {index + 1}
                          </span>
                          <div>
                            <div className="text-white text-sm font-medium">{spot.district}</div>
                            <div className="text-gray-400 text-xs">{spot.state}</div>
                          </div>
                        </div>
                        <div className="text-right">
                          <div className="text-red-400 text-sm font-medium">
                            {spot.enrollment_density.toFixed(1)}
                          </div>
                          <div className="text-gray-500 text-xs">density</div>
                        </div>
                      </div>
                    ))}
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
