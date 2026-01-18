"use client";

import React from "react";
import { cn, formatNumber } from "@/lib/utils";
import { LucideIcon } from "lucide-react";

interface KPICardProps {
  title: string;
  value: number | string;
  subtitle?: string;
  icon?: LucideIcon;
  trend?: "up" | "down" | "neutral";
  trendValue?: string;
  color?: "blue" | "green" | "purple" | "orange" | "pink";
  className?: string;
}

const colorClasses = {
  blue: "from-blue-500/20 to-cyan-500/20 border-blue-500/30",
  green: "from-emerald-500/20 to-green-500/20 border-emerald-500/30",
  purple: "from-purple-500/20 to-violet-500/20 border-purple-500/30",
  orange: "from-orange-500/20 to-amber-500/20 border-orange-500/30",
  pink: "from-pink-500/20 to-rose-500/20 border-pink-500/30",
};

const iconColorClasses = {
  blue: "text-blue-400",
  green: "text-emerald-400",
  purple: "text-purple-400",
  orange: "text-orange-400",
  pink: "text-pink-400",
};

export function KPICard({
  title,
  value,
  subtitle,
  icon: Icon,
  trend,
  trendValue,
  color = "blue",
  className,
}: KPICardProps) {
  const displayValue = typeof value === "number" ? formatNumber(value) : value;

  return (
    <div
      className={cn(
        "relative overflow-hidden rounded-2xl border p-6 backdrop-blur-lg bg-gradient-to-br",
        colorClasses[color],
        "hover:scale-[1.02] transition-all duration-300",
        className
      )}
    >
      {/* Background glow effect */}
      <div className="absolute -top-12 -right-12 w-24 h-24 rounded-full bg-white/5 blur-2xl" />
      
      <div className="relative">
        <div className="flex items-start justify-between">
          <div>
            <p className="text-sm font-medium text-gray-400 mb-1">{title}</p>
            <p className="text-3xl font-bold text-white tracking-tight">{displayValue}</p>
            {subtitle && (
              <p className="text-xs text-gray-500 mt-1">{subtitle}</p>
            )}
          </div>
          {Icon && (
            <div className={cn("p-3 rounded-xl bg-white/5", iconColorClasses[color])}>
              <Icon className="w-6 h-6" />
            </div>
          )}
        </div>

        {trend && trendValue && (
          <div className="mt-4 flex items-center gap-2">
            <span
              className={cn(
                "text-sm font-medium",
                trend === "up" && "text-emerald-400",
                trend === "down" && "text-red-400",
                trend === "neutral" && "text-gray-400"
              )}
            >
              {trend === "up" && "↑"}
              {trend === "down" && "↓"}
              {trendValue}
            </span>
            <span className="text-xs text-gray-500">vs previous period</span>
          </div>
        )}
      </div>
    </div>
  );
}
