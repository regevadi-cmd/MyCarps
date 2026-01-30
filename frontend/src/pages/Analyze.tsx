import { useEffect, useState } from "react";
import { apiGet, apiPost } from "../api/client";
import SectionHeader from "../components/SectionHeader";
import Heatmap from "../components/Heatmap";
import StatCard from "../components/StatCard";
import { Line, LineChart, ResponsiveContainer, Tooltip, XAxis, YAxis } from "recharts";

interface HouseEdgeRow {
  bet_type: string;
  ev: number;
  variance: number;
  stdev: number;
  house_edge: number;
  notes: string;
}

interface HeatmapResponse {
  x_values: any[];
  y_values: any[];
  matrix: number[][];
}

export default function Analyze() {
  const [rows, setRows] = useState<HouseEdgeRow[]>([]);
  const [metric, setMetric] = useState("house_edge");
  const [passHeatmap, setPassHeatmap] = useState<HeatmapResponse | null>(null);
  const [placeHeatmap, setPlaceHeatmap] = useState<HeatmapResponse | null>(null);
  const [fieldHeatmap, setFieldHeatmap] = useState<HeatmapResponse | null>(null);
  const [bankrollSeries, setBankrollSeries] = useState<number[]>([]);

  useEffect(() => {
    apiGet<{ rows: HouseEdgeRow[] }>("/api/odds/house-edge").then((data) => setRows(data.rows));
  }, []);

  useEffect(() => {
    apiPost<HeatmapResponse>("/api/odds/heatmap", {
      bet_type: "pass_odds",
      metric,
      x_values: [1, 2, 3, 4, 5, 10],
      y_values: ["Pass + Odds"]
    }).then(setPassHeatmap);

    apiPost<HeatmapResponse>("/api/odds/heatmap", {
      bet_type: "place",
      metric,
      x_values: [4, 5, 6, 8, 9, 10],
      y_values: ["Place"]
    }).then(setPlaceHeatmap);

    apiPost<HeatmapResponse>("/api/odds/heatmap", {
      bet_type: "field",
      metric,
      x_values: [2, 3],
      y_values: [2, 3]
    }).then(setFieldHeatmap);
  }, [metric]);

  const runSimulation = async (name: string) => {
    const result = await apiPost<any>("/api/simulate", {
      strategy: { name, base_bet: 10, odds_multiple: 3 },
      bankroll: 1000,
      rolls: 300
    });
    setBankrollSeries(result.bankroll_series || []);
  };

  return (
    <div className="space-y-8">
      <div className="grid gap-4 md:grid-cols-3">
        <StatCard label="Core Bets" value={rows.length} hint="House edge entries" />
        <StatCard label="Metric" value={metric.toUpperCase()} hint="Heatmap metric" />
        <StatCard label="Simulation" value={bankrollSeries.length ? "Loaded" : "Idle"} hint="Run a preset" />
      </div>

      <div className="card p-6">
        <SectionHeader title="House Edge Table" subtitle="Canonical edges by bet type" />
        <div className="overflow-auto">
          <table className="min-w-full text-left text-sm">
            <thead className="text-xs uppercase text-slate-400">
              <tr>
                <th className="pb-3">Bet</th>
                <th className="pb-3">House Edge</th>
                <th className="pb-3">EV</th>
                <th className="pb-3">Stdev</th>
                <th className="pb-3">Notes</th>
              </tr>
            </thead>
            <tbody className="text-sm">
              {rows.map((row) => (
                <tr key={row.bet_type} className="border-t border-white/5">
                  <td className="py-3 font-semibold">{row.bet_type}</td>
                  <td className="py-3">{(row.house_edge * 100).toFixed(3)}%</td>
                  <td className="py-3">{row.ev.toFixed(5)}</td>
                  <td className="py-3">{row.stdev.toFixed(4)}</td>
                  <td className="py-3 text-xs text-slate-400">{row.notes}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>

      <div className="grid gap-6 lg:grid-cols-3">
        <div className="card p-6">
          <SectionHeader title="Metric" subtitle="Switch heatmap metric" />
          <div className="flex flex-col gap-2">
            {[
              { value: "house_edge", label: "House Edge" },
              { value: "ev", label: "Expected Value" },
              { value: "variance", label: "Variance" }
            ].map((item) => (
              <button
                key={item.value}
                className={`btn ${metric === item.value ? "btn-primary" : "btn-secondary"}`}
                onClick={() => setMetric(item.value)}
              >
                {item.label}
              </button>
            ))}
          </div>
        </div>

        {passHeatmap && (
          <Heatmap
            title="Odds Multiple vs Metric"
            xLabels={passHeatmap.x_values}
            yLabels={passHeatmap.y_values}
            matrix={passHeatmap.matrix}
            format={(value) => value.toFixed(4)}
          />
        )}

        {placeHeatmap && (
          <Heatmap
            title="Place Numbers vs Metric"
            xLabels={placeHeatmap.x_values}
            yLabels={placeHeatmap.y_values}
            matrix={placeHeatmap.matrix}
            format={(value) => value.toFixed(4)}
          />
        )}
      </div>

      {fieldHeatmap && (
        <Heatmap
          title="Field Payout Variants (2 vs 12)"
          xLabels={fieldHeatmap.x_values.map((v) => `2 pays ${v}x`)}
          yLabels={fieldHeatmap.y_values.map((v) => `12 pays ${v}x`)}
          matrix={fieldHeatmap.matrix}
          format={(value) => value.toFixed(4)}
        />
      )}

      <div className="card p-6">
        <SectionHeader title="Strategy Simulation" subtitle="Preview bankroll trajectory" />
        <div className="flex flex-wrap gap-2">
          <button className="btn btn-secondary" onClick={() => runSimulation("pass_odds")}>Pass + Odds</button>
          <button className="btn btn-secondary" onClick={() => runSimulation("dont_pass_odds")}>Don't Pass + Odds</button>
          <button className="btn btn-secondary" onClick={() => runSimulation("place_6_8")}>Place 6/8</button>
          <button className="btn btn-secondary" onClick={() => runSimulation("iron_cross")}>Iron Cross</button>
        </div>
        <div className="mt-6 h-64">
          {bankrollSeries.length === 0 ? (
            <div className="flex h-full items-center justify-center text-sm text-slate-400">
              Run a preset to view a chart.
            </div>
          ) : (
            <ResponsiveContainer width="100%" height="100%">
              <LineChart data={bankrollSeries.map((value, idx) => ({ index: idx, value }))}>
                <XAxis dataKey="index" stroke="#94a3b8" />
                <YAxis stroke="#94a3b8" />
                <Tooltip />
                <Line type="monotone" dataKey="value" stroke="#34d399" strokeWidth={2} dot={false} />
              </LineChart>
            </ResponsiveContainer>
          )}
        </div>
      </div>
    </div>
  );
}
