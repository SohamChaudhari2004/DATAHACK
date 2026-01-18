import { clsx, type ClassValue } from "clsx";

export function cn(...inputs: ClassValue[]) {
  return clsx(inputs);
}

export function formatNumber(num: number): string {
  if (num >= 1000000) {
    return (num / 1000000).toFixed(2) + "M";
  }
  if (num >= 1000) {
    return (num / 1000).toFixed(1) + "K";
  }
  return num.toLocaleString();
}

export function formatPercentage(num: number): string {
  return num.toFixed(1) + "%";
}

export function getColorForValue(value: number, max: number): string {
  const ratio = value / max;
  if (ratio > 0.7) return "#22c55e"; // green
  if (ratio > 0.4) return "#eab308"; // yellow
  return "#ef4444"; // red
}

export function getRiskColor(risk: "HIGH" | "MEDIUM" | "LOW"): string {
  switch (risk) {
    case "HIGH":
      return "#ef4444";
    case "MEDIUM":
      return "#f59e0b";
    case "LOW":
      return "#22c55e";
    default:
      return "#6b7280";
  }
}

export function getPriorityColor(priority: "HIGH" | "MEDIUM" | "LOW"): string {
  return getRiskColor(priority);
}
