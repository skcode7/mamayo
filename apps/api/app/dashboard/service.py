from __future__ import annotations

from datetime import date, timedelta

from sqlalchemy.orm import Session

from ..time import utcnow
from ..goals.service import WeeklyGoalService, local_today
from .repository import DashboardRepository
from .schemas import (
    ActivitySummary,
    CompetitionSummary,
    DashboardActivities,
    DashboardCompetitions,
    DashboardHealth,
    DashboardPeriod,
    DashboardPlan,
    DashboardSummary,
    DashboardTraining,
    HealthAverages,
    HealthLatest,
    ScheduledWorkoutSummary,
    SportBreakdown,
)


class DashboardService:
    def __init__(self, session: Session) -> None:
        self.session = session
        self.repository = DashboardRepository(session)

    def summary(
        self, *, days: int = 28, today: date | None = None
    ) -> DashboardSummary:
        end = today or local_today(self.session)
        start = end - timedelta(days=days - 1)

        activities = self.repository.activity_aggregates(start, end)
        breakdown = self.repository.activities_by_sport(start, end)
        recent_activities = self.repository.recent_activities()
        latest_health = self.repository.latest_health(start, end)
        health_averages = self.repository.health_averages(start, end)
        active_plan = self.repository.active_plan()
        upcoming = self.repository.upcoming_workouts(end)
        competitions = self.repository.recent_competitions()
        weekly_goal = WeeklyGoalService(self.session).progress(today=end)

        pace = None
        if activities.pace_distance_meters:
            pace = round(
                activities.pace_duration_seconds
                / (activities.pace_distance_meters / 1000)
            )

        return DashboardSummary(
            period=DashboardPeriod(from_date=start, to_date=end, days=days),
            weekly_goal=weekly_goal,
            activities=DashboardActivities(
                count=activities.count,
                distance_meters=activities.distance_meters,
                duration_seconds=activities.duration_seconds,
                avg_pace_seconds_per_km=pace,
                avg_hr=_rounded(activities.avg_hr),
                by_sport=[
                    SportBreakdown(
                        sport_type=sport_type,
                        sport_name=sport_name,
                        count=count,
                        distance_meters=distance_meters,
                        duration_seconds=duration_seconds,
                    )
                    for sport_type, sport_name, count, distance_meters, duration_seconds in breakdown
                ],
                recent=[ActivitySummary.from_row(row) for row in recent_activities],
            ),
            health=DashboardHealth(
                latest=(
                    HealthLatest.from_row(latest_health)
                    if latest_health is not None
                    else None
                ),
                averages=HealthAverages(
                    hrv_avg_ms=_rounded(health_averages.hrv_avg_ms),
                    resting_hr=_rounded(health_averages.resting_hr),
                    sleep_total_minutes=_rounded(
                        health_averages.sleep_total_minutes
                    ),
                    recovery_pct=_rounded(health_averages.recovery_pct),
                    stress_avg=_rounded(health_averages.stress_avg),
                ),
            ),
            training=DashboardTraining(
                active_plan=(
                    DashboardPlan.from_row(active_plan)
                    if active_plan is not None
                    else None
                ),
                upcoming=[
                    ScheduledWorkoutSummary.from_row(row) for row in upcoming
                ],
            ),
            competitions=DashboardCompetitions(
                recent=[
                    CompetitionSummary.from_row(row) for row in competitions
                ]
            ),
            generated_at=utcnow(),
        )


def _rounded(value: float | None) -> int | None:
    return int(round(value)) if value is not None else None
