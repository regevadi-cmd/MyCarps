import { useEffect, useMemo, useState } from "react";
import { apiPost } from "../api/client";
import SectionHeader from "../components/SectionHeader";
import StatCard from "../components/StatCard";

interface Bet {
  id: string;
  type: string;
  amount: number;
  point?: number | null;
  number?: number | null;
  parent_id?: string | null;
}

interface GameState {
  game_id: string;
  bankroll: number;
  point?: number | null;
  bets: Bet[];
  roll_count: number;
  history: Array<{ total: number; die1: number; die2: number; point_after?: number | null }>;
}

export default function Play() {
  const [state, setState] = useState<GameState | null>(null);
  const [messages, setMessages] = useState<string[]>([]);
  const [resolved, setResolved] = useState<any[]>([]);
  const [loading, setLoading] = useState(false);
  const [betAmount, setBetAmount] = useState(10);

  useEffect(() => {
    apiPost<GameState>("/api/game/new", { bankroll: 1000 }).then(setState).catch(() => {
      setState(null);
    });
  }, []);

  const activeBets = useMemo(() => state?.bets ?? [], [state]);
  const passBet = activeBets.find((b) => b.type === "pass_line");
  const lastRoll = state?.history?.[state.history.length - 1];

  const placeBet = async (betType: string, params: Record<string, any> = {}) => {
    if (!state) return;
    try {
      const data = await apiPost<{ state: GameState }>(`/api/game/${state.game_id}/bet`, {
        bet_type: betType,
        amount: betAmount,
        params
      });
      setState(data.state);
    } catch (err) {
      console.error(err);
    }
  };

  const roll = async () => {
    if (!state) return;
    setLoading(true);
    try {
      const data = await apiPost<any>(`/api/game/${state.game_id}/roll`);
      setState(data.state);
      setMessages(data.messages || []);
      setResolved(data.resolved || []);
    } finally {
      setLoading(false);
    }
  };

  if (!state) {
    return <div className="card p-6">Loading...</div>;
  }

  return (
    <div className="space-y-8">
      <div className="grid gap-4 md:grid-cols-3">
        <StatCard label="Bankroll" value={`$${state.bankroll.toFixed(2)}`} hint="Live bankroll after resolved bets" />
        <StatCard label="Point" value={state.point ?? "Come-out"} hint="Current table state" />
        <StatCard label="Last Roll" value={lastRoll?.total ?? "-"} hint="Most recent total" />
      </div>

      <div className="grid gap-6 lg:grid-cols-[1.2fr_0.8fr]">
        <div className="card p-6">
          <SectionHeader title="Interactive Table" subtitle="Place bets and roll the dice." />
          <div className="flex flex-wrap items-center gap-3">
            <label className="text-sm text-slate-300">Bet Amount</label>
            <input
              type="number"
              value={betAmount}
              onChange={(e) => setBetAmount(parseFloat(e.target.value))}
              className="w-24 rounded-lg border border-white/10 bg-white/5 px-3 py-2 text-sm"
            />
            <button className="btn btn-primary" onClick={roll} disabled={loading}>
              {loading ? "Rolling..." : "Roll"}
            </button>
          </div>

          <div className="mt-6 grid gap-3 md:grid-cols-2">
            <button className="btn btn-secondary" onClick={() => placeBet("pass_line")}>Pass Line</button>
            <button className="btn btn-secondary" onClick={() => placeBet("dont_pass")}>Don't Pass</button>
            <button className="btn btn-secondary" onClick={() => placeBet("come")}>Come</button>
            <button className="btn btn-secondary" onClick={() => placeBet("dont_come")}>Don't Come</button>
            <button className="btn btn-secondary" onClick={() => placeBet("field")}>Field</button>
            <button className="btn btn-secondary" onClick={() => placeBet("place", { number: 6 })}>Place 6</button>
            <button className="btn btn-secondary" onClick={() => placeBet("place", { number: 8 })}>Place 8</button>
            <button className="btn btn-secondary" onClick={() => placeBet("hardway", { number: 6 })}>Hard 6</button>
            {passBet && state.point ? (
              <button className="btn btn-primary" onClick={() => placeBet("odds", { parent_id: passBet.id })}>
                Add Odds to Pass
              </button>
            ) : null}
          </div>
        </div>

        <div className="space-y-4">
          <div className="card p-6">
            <SectionHeader title="Active Bets" subtitle="Live wagers on the table" />
            <div className="space-y-2 text-sm">
              {activeBets.length === 0 && <p className="text-slate-400">No active bets.</p>}
              {activeBets.map((bet) => (
                <div key={bet.id} className="flex items-center justify-between rounded-lg border border-white/10 px-3 py-2">
                  <div>
                    <p className="font-semibold">{bet.type.replace("_", " ")}</p>
                    <p className="text-xs text-slate-400">{bet.number ? `Number ${bet.number}` : bet.point ? `Point ${bet.point}` : ""}</p>
                  </div>
                  <span>${bet.amount.toFixed(2)}</span>
                </div>
              ))}
            </div>
          </div>

          <div className="card p-6">
            <SectionHeader title="Roll Breakdown" subtitle="Explain what happened" />
            {messages.length === 0 ? (
              <p className="text-sm text-slate-400">Roll to see outcomes.</p>
            ) : (
              <div className="space-y-2 text-sm">
                {messages.map((msg, idx) => (
                  <div key={idx} className="rounded-lg border border-white/10 px-3 py-2">
                    {msg}
                  </div>
                ))}
              </div>
            )}
            {resolved.length > 0 && (
              <div className="mt-4 text-xs text-slate-400">
                Resolved: {resolved.map((r) => `${r.type} (${r.outcome})`).join(", ")}
              </div>
            )}
          </div>
        </div>
      </div>

      <div className="card p-6">
        <SectionHeader title="Roll History" subtitle="Last 20 rolls" />
        <div className="flex flex-wrap gap-2">
          {state.history.map((roll, idx) => (
            <span key={idx} className="badge text-slate-200">
              {roll.total}
            </span>
          ))}
        </div>
      </div>
    </div>
  );
}
