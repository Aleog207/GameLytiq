// ---------------------------------------------------------------------------
// Auth
// ---------------------------------------------------------------------------

export interface UserRead {
  id: string;
  email: string;
  full_name: string;
  is_active: boolean;
  role: "user" | "admin";
  plan: "free" | "pro" | "enterprise";
  created_at: string;
}

export interface AdminStats {
  total_users: number;
  active_users: number;
  total_reports: number;
  reports_today: number;
}

export interface UsageSummary {
  plan: string;
  plan_label: string;
  daily_limit: number;
  used_today: number;
  remaining_today: number;
  reset_at: string;
}

export interface TokenResponse {
  access_token: string;
  token_type: string;
  user: UserRead;
}

// ---------------------------------------------------------------------------
// Core domain
// ---------------------------------------------------------------------------

export interface TeamRead {
  id: string;
  name: string;
  city: string;
  abbreviation: string;
  logo_url: string | null;
  created_at: string;
  updated_at: string;
}

export interface PlayerRead {
  id: string;
  first_name: string;
  last_name: string;
  position: "PG" | "SG" | "SF" | "PF" | "C";
  jersey_number: number | null;
  team_id: string | null;
  created_at: string;
  updated_at: string;
}

export interface CompetitionRead {
  id: string;
  name: string;
  type: string;
}

export interface MatchReadDetail {
  id: string;
  competition_id: string;
  competition: CompetitionRead;
  home_team_id: string;
  home_team: TeamRead;
  away_team_id: string;
  away_team: TeamRead;
  home_score: number | null;
  away_score: number | null;
  played_at: string;
  status: "scheduled" | "live" | "finished" | "cancelled";
  created_at: string;
  updated_at: string;
}

// ---------------------------------------------------------------------------
// Stats & analytics
// ---------------------------------------------------------------------------

export interface TeamMatchAnalytics {
  id: string;
  match_id: string;
  team_id: string;
  team: TeamRead;
  points: number;
  rebounds: number;
  assists: number;
  steals: number;
  blocks: number;
  turnovers: number;
  fouls: number;
  field_goals_made: number;
  field_goals_attempted: number;
  three_points_made: number;
  three_points_attempted: number;
  free_throws_made: number;
  free_throws_attempted: number;
  field_goal_percentage: number | null;
  three_point_percentage: number | null;
  free_throw_percentage: number | null;
  assist_to_turnover_ratio: number | null;
}

export interface PlayerMatchAnalytics {
  id: string;
  match_id: string;
  player_id: string;
  team_id: string;
  player: PlayerRead;
  team: TeamRead;
  minutes_played: string;
  points: number;
  rebounds: number;
  assists: number;
  steals: number;
  blocks: number;
  turnovers: number;
  fouls: number;
  field_goals_made: number;
  field_goals_attempted: number;
  three_points_made: number;
  three_points_attempted: number;
  free_throws_made: number;
  free_throws_attempted: number;
  field_goal_percentage: number | null;
  three_point_percentage: number | null;
  free_throw_percentage: number | null;
  simple_efficiency: number;
}

// ---------------------------------------------------------------------------
// Dashboard
// ---------------------------------------------------------------------------

export interface DashboardSummary {
  teams: number;
  players: number;
  matches: number;
  analysis_reports: number;
}

// ---------------------------------------------------------------------------
// Trends & comparisons
// ---------------------------------------------------------------------------

export type TrendDirection = "up" | "down" | "flat" | "no_data";

export interface TrendMetric {
  last_game: number | null;
  recent_avg: number;
  delta: number | null;
  direction: TrendDirection;
}

export interface TeamBrief {
  id: string;
  name: string;
  abbreviation: string;
  city: string;
}

export interface PlayerBrief {
  id: string;
  full_name: string;
  position: string;
  jersey_number: number | null;
}

export interface PlayerRecentGame {
  match_id: string;
  played_at: string;
  opponent: TeamBrief;
  points: number;
  rebounds: number;
  assists: number;
  simple_efficiency: number;
}

export interface PlayerTrendsResponse {
  player: PlayerBrief;
  current_team: TeamBrief | null;
  games_analyzed: number;
  points: TrendMetric;
  rebounds: TrendMetric;
  assists: TrendMetric;
  simple_efficiency: TrendMetric;
  recent_games: PlayerRecentGame[];
}

export interface TeamRecentGame {
  match_id: string;
  played_at: string;
  opponent: TeamBrief;
  is_home: boolean;
  result: "W" | "L" | null;
  team_score: number | null;
  opponent_score: number | null;
  points: number;
  rebounds: number;
  assists: number;
}

export interface TeamTrendsResponse {
  team: TeamBrief;
  games_analyzed: number;
  points: TrendMetric;
  rebounds: TrendMetric;
  assists: TrendMetric;
  assist_to_turnover_ratio: TrendMetric;
  recent_games: TeamRecentGame[];
}

export interface ComparisonStat {
  home: number | null;
  away: number | null;
  advantage: "home" | "away" | "equal" | "no_data";
}

export interface MatchComparisonResponse {
  match_id: string;
  home_team: TeamBrief;
  away_team: TeamBrief;
  home_score: number | null;
  away_score: number | null;
  points: ComparisonStat;
  rebounds: ComparisonStat;
  assists: ComparisonStat;
  steals: ComparisonStat;
  turnovers: ComparisonStat;
  field_goal_percentage: ComparisonStat;
  three_point_percentage: ComparisonStat;
  free_throw_percentage: ComparisonStat;
  assist_to_turnover_ratio: ComparisonStat;
}

// ---------------------------------------------------------------------------
// Analysis reports
// ---------------------------------------------------------------------------

export interface AnalysisReport {
  id: string;
  subject_type: "match" | "player" | "team";
  match_id: string | null;
  player_id: string | null;
  team_id: string | null;
  created_by_user_id: string | null;
  agent_name: string;
  analysis_text: string;
  status: "ok" | "error";
  created_at: string;
  updated_at: string;
}

/** @deprecated use AnalysisReport */
export type MatchAnalysis = AnalysisReport;
