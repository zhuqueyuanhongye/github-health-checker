import { useMemo, useState } from "react";
import {
  Activity,
  AlertCircle,
  BrainCircuit,
  CheckCircle2,
  Clock3,
  Code2,
  ExternalLink,
  Eye,
  GitFork,
  Gauge,
  Loader2,
  Radar,
  Search,
  ShieldCheck,
  Sparkles,
  Star,
} from "lucide-react";
import {
  Bar,
  BarChart,
  Cell,
  Pie,
  PieChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || "http://127.0.0.1:8000";

const LANGUAGE_COLORS = [
  "#22d3ee",
  "#34d399",
  "#a78bfa",
  "#f59e0b",
  "#fb7185",
  "#60a5fa",
  "#f472b6",
  "#84cc16",
];

const EXAMPLE_URLS = [
  "https://github.com/facebook/react",
  "https://github.com/vercel/next.js",
  "https://github.com/python/cpython",
];

function App() {
  const [url, setUrl] = useState("https://github.com/facebook/react");
  const [analysis, setAnalysis] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  async function handleSubmit(event) {
    event.preventDefault();
    setLoading(true);
    setError("");
    setAnalysis(null);

    try {
      const response = await fetch(`${API_BASE_URL}/api/analyze`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ url }),
      });
      const data = await response.json();
      if (!response.ok) {
        throw new Error(data.detail || "分析失败，请稍后重试");
      }
      setAnalysis(data);
    } catch (err) {
      setError(err.message || "分析失败，请稍后重试");
    } finally {
      setLoading(false);
    }
  }

  return (
    <main className="min-h-screen overflow-hidden bg-[#050814] text-slate-100">
      <div className="pointer-events-none fixed inset-0 grid-bg opacity-50" />
      <div className="pointer-events-none fixed inset-0 bg-[radial-gradient(circle_at_15%_20%,rgba(34,211,238,0.14),transparent_28%),radial-gradient(circle_at_80%_15%,rgba(167,139,250,0.12),transparent_24%),linear-gradient(135deg,rgba(5,8,20,0.2),rgba(2,6,23,0.96))]" />

      <div className="relative mx-4 flex max-w-7xl flex-col gap-6 py-6 sm:mx-6 lg:mx-auto lg:w-full lg:px-8">
        <Header />
        <SearchConsole
          url={url}
          setUrl={setUrl}
          onSubmit={handleSubmit}
          loading={loading}
          examples={EXAMPLE_URLS}
        />

        {error ? <ErrorBanner message={error} /> : null}
        {loading ? <LoadingPanel /> : null}
        {analysis ? <Dashboard analysis={analysis} /> : <EmptyState />}
      </div>
    </main>
  );
}

function Header() {
  return (
    <section className="flex flex-col gap-4 py-2 lg:flex-row lg:items-end lg:justify-between">
      <div className="min-w-0">
        <div className="mb-3 inline-flex items-center gap-2 rounded-full border border-cyan-300/20 bg-cyan-300/10 px-3 py-1 text-xs font-medium text-cyan-100">
          <Radar className="h-3.5 w-3.5" />
          Repository Intelligence Scanner
        </div>
        <h1 className="text-3xl font-semibold tracking-normal text-white sm:text-4xl">
          GitHub 仓库体检工具
        </h1>
        <p className="mt-3 max-w-2xl text-sm leading-6 text-slate-300">
          输入公开仓库地址，实时分析项目热度、维护活跃度、语言结构和 AI 风险建议。
        </p>
      </div>
      <div className="grid w-full max-w-full grid-cols-3 gap-2 rounded-lg border border-white/10 bg-white/[0.04] p-2 text-center text-xs text-slate-300 sm:w-auto">
        <Signal label="API" value="GitHub" tone="cyan" />
        <Signal label="AI" value="LLM" tone="violet" />
        <Signal label="Mode" value="Live" tone="green" />
      </div>
    </section>
  );
}

function Signal({ label, value, tone }) {
  const tones = {
    cyan: "text-cyan-200",
    violet: "text-violet-200",
    green: "text-emerald-200",
  };
  return (
    <div className="min-w-20 rounded-md bg-black/20 px-3 py-2">
      <div className="font-mono text-[10px] uppercase text-slate-500">{label}</div>
      <div className={`font-mono text-sm ${tones[tone]}`}>{value}</div>
    </div>
  );
}

function SearchConsole({ url, setUrl, onSubmit, loading, examples }) {
  return (
    <section className="overflow-hidden rounded-lg border border-cyan-300/20 bg-slate-950/70 p-4 shadow-glow backdrop-blur">
      <form onSubmit={onSubmit} className="flex flex-col gap-3 lg:flex-row">
        <div className="relative min-w-0 flex-1">
          <Code2 className="pointer-events-none absolute left-3 top-1/2 h-5 w-5 -translate-y-1/2 text-cyan-200" />
          <input
            value={url}
            onChange={(event) => setUrl(event.target.value)}
            placeholder="https://github.com/owner/repo"
            className="h-12 w-full rounded-md border border-white/10 bg-black/30 pl-11 pr-4 font-mono text-sm text-white outline-none transition focus:border-cyan-300/60 focus:ring-2 focus:ring-cyan-300/20"
          />
        </div>
        <button
          type="submit"
          disabled={loading}
          className="inline-flex h-12 w-full items-center justify-center gap-2 rounded-md bg-cyan-300 px-5 text-sm font-semibold text-slate-950 transition hover:bg-cyan-200 disabled:cursor-not-allowed disabled:opacity-60 lg:w-auto"
        >
          {loading ? <Loader2 className="h-4 w-4 animate-spin" /> : <Search className="h-4 w-4" />}
          {loading ? "扫描中" : "开始体检"}
        </button>
      </form>

      <div className="mt-3 flex flex-wrap gap-2">
        {examples.map((example) => (
          <button
            key={example}
            type="button"
            onClick={() => setUrl(example)}
            className="rounded-full border border-white/10 bg-white/[0.04] px-3 py-1 text-xs text-slate-300 transition hover:border-cyan-300/40 hover:text-cyan-100"
          >
            {example.replace("https://github.com/", "")}
          </button>
        ))}
      </div>
    </section>
  );
}

function ErrorBanner({ message }) {
  return (
    <div className="flex items-start gap-3 rounded-lg border border-rose-300/30 bg-rose-950/40 p-4 text-sm text-rose-100">
      <AlertCircle className="mt-0.5 h-5 w-5 shrink-0" />
      <span>{message}</span>
    </div>
  );
}

function LoadingPanel() {
  return (
    <section className="rounded-lg border border-white/10 bg-white/[0.04] p-8 text-center">
      <Loader2 className="mx-auto h-8 w-8 animate-spin text-cyan-200" />
      <p className="mt-3 text-sm text-slate-300">正在连接 GitHub API 并生成项目健康画像...</p>
    </section>
  );
}

function EmptyState() {
  return (
    <section className="grid gap-4 lg:grid-cols-3">
      {[
        ["输入仓库 URL", "支持公开 GitHub 仓库，粘贴 owner/repo 地址即可。"],
        ["实时抓取指标", "后端聚合仓库信息、语言分布和维护信号。"],
        ["生成健康评分", "内置规则评估，并可接入兼容模型生成智能点评。"],
      ].map(([title, text]) => (
        <div key={title} className="rounded-lg border border-white/10 bg-white/[0.04] p-5">
          <CheckCircle2 className="mb-4 h-5 w-5 text-emerald-300" />
          <h2 className="text-base font-semibold text-white">{title}</h2>
          <p className="mt-2 text-sm leading-6 text-slate-400">{text}</p>
        </div>
      ))}
    </section>
  );
}

function Dashboard({ analysis }) {
  const { repository, metrics, languages, score, ai } = analysis;
  const issueRatio = metrics.stars > 0 ? ((metrics.open_issues / metrics.stars) * 100).toFixed(2) : "0.00";

  return (
    <div className="space-y-6">
      <RepositoryHero repository={repository} metrics={metrics} score={score} />

      <section className="grid gap-4 md:grid-cols-2 xl:grid-cols-4">
        <MetricCard icon={Star} label="Stars" value={formatNumber(metrics.stars)} tone="amber" />
        <MetricCard icon={GitFork} label="Forks" value={formatNumber(metrics.forks)} tone="cyan" />
        <MetricCard icon={Eye} label="Watchers" value={formatNumber(metrics.watchers)} tone="violet" />
        <MetricCard icon={AlertCircle} label="Open Issues" value={formatNumber(metrics.open_issues)} hint={`${issueRatio}% of stars`} tone="rose" />
      </section>

      <section className="grid gap-6 xl:grid-cols-[1.05fr_0.95fr]">
        <Panel title="语言分布" icon={Code2}>
          <LanguageChart languages={languages} />
        </Panel>
        <Panel title="评分雷达" icon={Gauge}>
          <ScorePanel score={score} ai={ai} />
        </Panel>
      </section>

      <section className="grid gap-6 xl:grid-cols-[0.9fr_1.1fr]">
        <Panel title="维护信号" icon={Activity}>
          <MaintenancePanel repository={repository} metrics={metrics} />
        </Panel>
        <Panel title={ai.enabled ? "AI 项目点评" : "规则建议"} icon={BrainCircuit}>
          <AiPanel ai={ai} />
        </Panel>
      </section>
    </div>
  );
}

function RepositoryHero({ repository, metrics, score }) {
  return (
    <section className="rounded-lg border border-white/10 bg-white/[0.05] p-5 backdrop-blur">
      <div className="flex flex-col gap-5 lg:flex-row lg:items-center lg:justify-between">
        <div className="min-w-0">
          <div className="flex flex-wrap items-center gap-2 text-sm text-slate-400">
            <Code2 className="h-4 w-4 text-cyan-200" />
            <span className="font-mono">{repository.owner}</span>
            <span>/</span>
            <span className="font-mono text-cyan-100">{repository.name}</span>
            <a
              href={repository.html_url}
              target="_blank"
              rel="noreferrer"
              className="inline-flex items-center gap-1 text-cyan-200 hover:text-cyan-100"
            >
              GitHub
              <ExternalLink className="h-3.5 w-3.5" />
            </a>
          </div>
          <h2 className="mt-2 break-words text-2xl font-semibold text-white">{repository.full_name}</h2>
          <p className="mt-2 max-w-3xl text-sm leading-6 text-slate-300">
            {repository.description || "该仓库没有填写描述。"}
          </p>
          <div className="mt-4 flex flex-wrap gap-2">
            <Badge icon={Code2}>{metrics.primary_language || "Unknown"}</Badge>
            <Badge icon={ShieldCheck}>{repository.license || "No license"}</Badge>
            <Badge icon={Clock3}>Pushed {formatDays(metrics.days_since_push)}</Badge>
          </div>
        </div>
        <div className="flex shrink-0 items-center gap-4 rounded-lg border border-cyan-300/20 bg-slate-950/70 p-4">
          <ScoreDial total={score.total} grade={score.grade} />
          <div>
            <div className="text-sm text-slate-400">Health Grade</div>
            <div className="text-xl font-semibold text-white">{score.label}</div>
            <div className="mt-1 font-mono text-xs text-cyan-200">{score.source}</div>
          </div>
        </div>
      </div>
    </section>
  );
}

function Badge({ icon: Icon, children }) {
  return (
    <span className="inline-flex items-center gap-1.5 rounded-full border border-white/10 bg-black/20 px-3 py-1 text-xs text-slate-300">
      <Icon className="h-3.5 w-3.5 text-cyan-200" />
      {children}
    </span>
  );
}

function MetricCard({ icon: Icon, label, value, hint, tone }) {
  const tones = {
    amber: "text-amber-200 bg-amber-300/10 border-amber-300/20",
    cyan: "text-cyan-200 bg-cyan-300/10 border-cyan-300/20",
    violet: "text-violet-200 bg-violet-300/10 border-violet-300/20",
    rose: "text-rose-200 bg-rose-300/10 border-rose-300/20",
  };
  return (
    <div className="rounded-lg border border-white/10 bg-white/[0.04] p-4">
      <div className="flex items-center justify-between">
        <span className="text-sm text-slate-400">{label}</span>
        <span className={`rounded-md border p-2 ${tones[tone]}`}>
          <Icon className="h-4 w-4" />
        </span>
      </div>
      <div className="mt-4 font-mono text-3xl font-semibold text-white">{value}</div>
      <div className="mt-1 min-h-5 text-xs text-slate-500">{hint || "Live GitHub metric"}</div>
    </div>
  );
}

function Panel({ title, icon: Icon, children }) {
  return (
    <section className="rounded-lg border border-white/10 bg-slate-950/60 p-5 backdrop-blur">
      <div className="mb-5 flex items-center gap-2">
        <Icon className="h-5 w-5 text-cyan-200" />
        <h3 className="text-base font-semibold text-white">{title}</h3>
      </div>
      {children}
    </section>
  );
}

function LanguageChart({ languages }) {
  const chartData = useMemo(() => languages.slice(0, 8), [languages]);
  if (!chartData.length) {
    return <p className="text-sm text-slate-400">GitHub 未返回语言分布，可能是空仓库或非代码型仓库。</p>;
  }

  return (
    <div className="grid gap-5 md:grid-cols-[220px_1fr]">
      <div className="h-56">
        <ResponsiveContainer width="100%" height="100%">
          <PieChart>
            <Pie data={chartData} dataKey="percentage" nameKey="name" innerRadius={58} outerRadius={86} paddingAngle={2}>
              {chartData.map((entry, index) => (
                <Cell key={entry.name} fill={LANGUAGE_COLORS[index % LANGUAGE_COLORS.length]} />
              ))}
            </Pie>
            <Tooltip
              formatter={(value) => [`${value}%`, "占比"]}
              contentStyle={{ background: "#020617", border: "1px solid rgba(255,255,255,0.12)", borderRadius: 8 }}
            />
          </PieChart>
        </ResponsiveContainer>
      </div>
      <div className="space-y-3">
        {chartData.map((language, index) => (
          <div key={language.name}>
            <div className="mb-1 flex items-center justify-between gap-3 text-sm">
              <span className="flex items-center gap-2 text-slate-200">
                <span className="h-2.5 w-2.5 rounded-full" style={{ backgroundColor: LANGUAGE_COLORS[index % LANGUAGE_COLORS.length] }} />
                {language.name}
              </span>
              <span className="font-mono text-slate-400">{language.percentage}%</span>
            </div>
            <div className="h-2 rounded-full bg-white/10">
              <div
                className="h-full rounded-full"
                style={{
                  width: `${language.percentage}%`,
                  backgroundColor: LANGUAGE_COLORS[index % LANGUAGE_COLORS.length],
                }}
              />
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}

function ScorePanel({ score, ai }) {
  return (
    <div className="grid gap-5 md:grid-cols-[170px_1fr]">
      <div className="flex items-center justify-center">
        <ScoreDial total={score.total} grade={score.grade} large />
      </div>
      <div>
        <div className="mb-4 flex flex-wrap items-center gap-2">
          <span className="rounded-full border border-emerald-300/20 bg-emerald-300/10 px-3 py-1 text-xs text-emerald-100">
            {score.label}
          </span>
          <span className="rounded-full border border-cyan-300/20 bg-cyan-300/10 px-3 py-1 text-xs text-cyan-100">
            {ai.enabled ? ai.source : "规则评分"}
          </span>
        </div>
        <div className="h-60">
          <ResponsiveContainer width="100%" height="100%">
            <BarChart data={score.components} layout="vertical" margin={{ left: 8, right: 8 }}>
              <XAxis type="number" domain={[0, "dataMax"]} hide />
              <YAxis type="category" dataKey="name" width={72} tick={{ fill: "#cbd5e1", fontSize: 12 }} />
              <Tooltip
                formatter={(value, name, props) => [`${value}/${props.payload.max_score}`, "得分"]}
                contentStyle={{ background: "#020617", border: "1px solid rgba(255,255,255,0.12)", borderRadius: 8 }}
              />
              <Bar dataKey="score" radius={[0, 6, 6, 0]} fill="#22d3ee" />
            </BarChart>
          </ResponsiveContainer>
        </div>
      </div>
    </div>
  );
}

function ScoreDial({ total, grade, large = false }) {
  const size = large ? "h-36 w-36" : "h-24 w-24";
  return (
    <div
      className={`${size} grid place-items-center rounded-full`}
      style={{
        background: `conic-gradient(#22d3ee ${total * 3.6}deg, rgba(255,255,255,0.09) 0deg)`,
      }}
    >
      <div className="grid h-[78%] w-[78%] place-items-center rounded-full bg-slate-950">
        <div className="text-center">
          <div className={`${large ? "text-4xl" : "text-2xl"} font-mono font-semibold text-white`}>{total}</div>
          <div className="font-mono text-xs text-cyan-200">GRADE {grade}</div>
        </div>
      </div>
    </div>
  );
}

function MaintenancePanel({ repository, metrics }) {
  const rows = [
    ["默认分支", repository.default_branch],
    ["仓库大小", `${formatNumber(metrics.size_kb)} KB`],
    ["README", metrics.has_readme ? "已检测到" : "未检测到"],
    ["创建时间", formatDate(repository.created_at)],
    ["更新时间", formatDate(repository.updated_at)],
    ["最近推送", formatDays(metrics.days_since_push)],
  ];

  return (
    <div className="space-y-3">
      {rows.map(([label, value]) => (
        <div key={label} className="flex items-center justify-between gap-4 rounded-md border border-white/10 bg-black/20 px-3 py-2">
          <span className="text-sm text-slate-400">{label}</span>
          <span className="break-all text-right font-mono text-sm text-slate-100">{value}</span>
        </div>
      ))}
      <div className="pt-2">
        <div className="mb-2 text-sm text-slate-400">Topics</div>
        <div className="flex flex-wrap gap-2">
          {repository.topics.length ? (
            repository.topics.slice(0, 12).map((topic) => (
              <span key={topic} className="rounded-full bg-cyan-300/10 px-2.5 py-1 text-xs text-cyan-100">
                {topic}
              </span>
            ))
          ) : (
            <span className="text-sm text-slate-500">暂无 topics</span>
          )}
        </div>
      </div>
    </div>
  );
}

function AiPanel({ ai }) {
  return (
    <div className="space-y-4">
      <div className="rounded-md border border-cyan-300/20 bg-cyan-300/10 p-4">
        <div className="mb-2 flex items-center gap-2 text-sm font-semibold text-cyan-100">
          <Sparkles className="h-4 w-4" />
          {ai.source}
        </div>
        <p className="text-sm leading-6 text-slate-200">{ai.summary}</p>
        {ai.error ? <p className="mt-2 text-xs text-amber-200">{ai.error}</p> : null}
      </div>
      <InsightList title="优点" items={ai.strengths} tone="emerald" />
      <InsightList title="风险" items={ai.risks} tone="rose" />
      <InsightList title="建议" items={ai.recommendations} tone="amber" />
    </div>
  );
}

function InsightList({ title, items, tone }) {
  const tones = {
    emerald: "text-emerald-200",
    rose: "text-rose-200",
    amber: "text-amber-200",
  };
  return (
    <div>
      <h4 className={`mb-2 text-sm font-semibold ${tones[tone]}`}>{title}</h4>
      <ul className="space-y-2">
        {items.map((item) => (
          <li key={item} className="rounded-md border border-white/10 bg-black/20 px-3 py-2 text-sm leading-6 text-slate-300">
            {item}
          </li>
        ))}
      </ul>
    </div>
  );
}

function formatNumber(value) {
  return new Intl.NumberFormat("en", { notation: value >= 100000 ? "compact" : "standard" }).format(value || 0);
}

function formatDate(value) {
  if (!value) return "Unknown";
  return new Intl.DateTimeFormat("zh-CN", { dateStyle: "medium" }).format(new Date(value));
}

function formatDays(days) {
  if (days === null || days === undefined) return "Unknown";
  if (days === 0) return "今天";
  return `${days} 天前`;
}

export default App;
