import { useEffect, useState } from "react";
import { StatsCard } from "../components/dashboard/StatsCard";
import { AgeDistributionChart } from "../components/dashboard/AgeDistributionChart";
import { GenderCompositionChart } from "../components/dashboard/GenderCompositionChart";
import { JoinTrendChart } from "../components/dashboard/JoinTrendChart";
import { TopEmployersChart } from "../components/dashboard/TopEmployersChart";
import { Calendar, Users, CheckCircle, Upload } from "lucide-react";
import { api, ChartData } from "../lib/api";

export default function Dashboard() {
  const [stats, setStats] = useState({
    totalEvents: 0,
    totalMembers: 0,
    accumMembers: 0,
    pensionMembers: 0,
  });
  const [chartData, setChartData] = useState({
    ageDistribution: [] as ChartData[],
    genderComposition: [] as ChartData[],
    joinTrend: [] as ChartData[],
    topEmployers: [] as ChartData[],
  });
  const [busy, setBusy] = useState(true);
  const [err, setErr] = useState<string | null>(null);

  useEffect(() => {
    (async () => {
      try {
        setBusy(true);
        
        // First, test the dashboard connection
        const testResult = await api.testDashboard();
        console.log("Dashboard test result:", testResult);
        
        const [
          totalEvents, 
          totalMembers, 
          accumMembers, 
          pensionMembers,
          ageDistribution,
          genderComposition,
          joinTrend,
          topEmployers
        ] = await Promise.all([
          api.totalEvents(),
          api.totalMembers(),
          api.accumMembers(),
          api.pensionMembers(),
          api.getAgeDistribution(),
          api.getGenderComposition(),
          api.getJoinTrend(),
          api.getTopEmployers(),
        ]);
        
        setStats({
          totalEvents: totalEvents.count,
          totalMembers: totalMembers.count,
          accumMembers: accumMembers.count,
          pensionMembers: pensionMembers.count,
        });
        
        setChartData({
          ageDistribution,
          genderComposition,
          joinTrend,
          topEmployers,
        });
        
        setErr(null);
      } catch (e: any) {
        console.error("Dashboard error:", e);
        setErr(e.message || "Failed to load dashboard");
      } finally {
        setBusy(false);
      }
    })();
  }, []);

  if (busy) return <div className="container">Loading dashboard…</div>;
  if (err) return (
    <div className="container" style={{ color: "#b91c1c", marginTop: 32 }}>
      <h2>Error loading dashboard</h2>
      <p>{err}</p>
      <button className="btn mt-4" onClick={() => window.location.reload()}>Retry</button>
    </div>
  );

  return (
    <div className="space-y-6">
      {/* Page Header */}
      <div>
        <h1 className="text-3xl font-bold">Dashboard</h1>
        <p className="text-muted-foreground">
          Overview of your marketing data automation platform
        </p>
      </div>
      
      {/* Stats Grid */}
      <div className="grid gap-4 md:grid-cols-2 lg:grid-cols-4">
        <StatsCard
          title="Total Events"
          value={stats.totalEvents}
          changeType="positive"
          icon={Calendar}
        />
        <StatsCard
          title="Total Members"
          value={stats.totalMembers}
          changeType="positive"
          icon={Users}
          iconColor="text-success"
        />
        <StatsCard
          title="Accum Members"
          value={stats.accumMembers}
          changeType="neutral"
          icon={CheckCircle}
          iconColor="text-warning"
        />
        <StatsCard
          title="Pension Members"
          value={stats.pensionMembers}
          changeType="positive"
          icon={Upload}
          iconColor="text-primary"
        />
      </div>

      {/* Charts Grid */}
      <div className="grid gap-6 md:grid-cols-2">
        <AgeDistributionChart data={chartData.ageDistribution} />
        <GenderCompositionChart data={chartData.genderComposition} />
        <JoinTrendChart data={chartData.joinTrend} />
        <TopEmployersChart data={chartData.topEmployers} />
      </div>
    </div>
  );
}
