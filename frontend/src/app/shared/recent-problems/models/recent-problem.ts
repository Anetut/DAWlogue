/** An error the window showed, kept for the Recent problems list (this session only). */
export interface RecentProblem {
  id: number;
  message: string;
  happenedAt: string; // ISO date
}
