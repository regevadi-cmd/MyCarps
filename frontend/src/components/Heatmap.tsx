import { useMemo } from "react";

interface HeatmapProps {
  title: string;
  xLabels: (string | number)[];
  yLabels: (string | number)[];
  matrix: number[][];
  format?: (value: number) => string;
}

function colorFor(value: number, min: number, max: number) {
  if (max === min) {
    return "hsl(160, 60%, 45%)";
  }
  const t = (value - min) / (max - min);
  const hue = 210 - 120 * t;
  return `hsl(${hue}, 70%, 45%)`;
}

export default function Heatmap({ title, xLabels, yLabels, matrix, format }: HeatmapProps) {
  const { min, max } = useMemo(() => {
    const values = matrix.flat();
    return {
      min: Math.min(...values),
      max: Math.max(...values)
    };
  }, [matrix]);

  return (
    <div className="card p-6">
      <div className="flex items-center justify-between">
        <h3 className="text-lg font-semibold">{title}</h3>
        <span className="badge text-emerald-200">Heatmap</span>
      </div>
      <div className="mt-4 overflow-auto">
        <div className="grid" style={{ gridTemplateColumns: `80px repeat(${xLabels.length}, minmax(48px, 1fr))` }}>
          <div />
          {xLabels.map((label) => (
            <div key={`x-${label}`} className="pb-2 text-center text-xs text-slate-300">
              {label}
            </div>
          ))}
          {yLabels.map((label, rowIdx) => (
            <div key={`row-${label}`} className="contents">
              <div className="pr-3 text-xs text-slate-300">{label}</div>
              {matrix[rowIdx].map((value, colIdx) => (
                <div
                  key={`${rowIdx}-${colIdx}`}
                  className="group relative m-0.5 h-10 rounded-lg border border-white/5"
                  style={{ backgroundColor: colorFor(value, min, max) }}
                >
                  <div className="absolute inset-0 flex items-center justify-center text-[10px] font-semibold text-slate-900 opacity-0 transition group-hover:opacity-100">
                    {format ? format(value) : value.toFixed(4)}
                  </div>
                </div>
              ))}
            </div>
          ))}
        </div>
      </div>
      <div className="mt-4 flex items-center justify-between text-xs text-slate-400">
        <span>Low {format ? format(min) : min.toFixed(4)}</span>
        <span>High {format ? format(max) : max.toFixed(4)}</span>
      </div>
    </div>
  );
}
