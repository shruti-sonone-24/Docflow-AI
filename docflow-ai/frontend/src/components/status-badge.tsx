const COLORS: Record<string, string> = {
  pending: "bg-yellow-100 text-yellow-800",
  classified: "bg-blue-100 text-blue-800",
  extracted: "bg-indigo-100 text-indigo-800",
  routed: "bg-purple-100 text-purple-800",
  processed: "bg-green-100 text-green-800",
  failed: "bg-red-100 text-red-800",
  critical: "bg-red-100 text-red-800",
  high: "bg-orange-100 text-orange-800",
  medium: "bg-yellow-100 text-yellow-800",
  low: "bg-gray-100 text-gray-600",
};

export function StatusBadge({ value }: { value: string | null }) {
  if (!value) return null;
  const color = COLORS[value] || "bg-gray-100 text-gray-600";
  return (
    <span className={`inline-block rounded-full px-2.5 py-0.5 text-xs font-medium ${color}`}>
      {value}
    </span>
  );
}
