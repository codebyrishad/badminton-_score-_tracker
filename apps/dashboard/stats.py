from datetime import timedelta

from django.db.models import Count, Q
from django.db.models.functions import TruncDate, TruncMonth
from django.utils import timezone

from apps.matches.models import Match
from apps.players.models import Player


def matches_for_player(player):
    return Match.objects.filter(Q(player1=player) | Q(player2=player) | Q(player1_partner=player) | Q(player2_partner=player))


def leaderboard_for_period(period="all"):
    now = timezone.localtime()
    qs = Match.objects.all()
    if period == "daily":
        qs = qs.filter(played_at__date=now.date())
    elif period == "weekly":
        qs = qs.filter(played_at__date__gte=now.date() - timedelta(days=7))
    elif period == "monthly":
        qs = qs.filter(played_at__year=now.year, played_at__month=now.month)

    rows = []
    for player in Player.objects.select_related("user").all():
        player_matches = qs.filter(Q(player1=player) | Q(player2=player) | Q(player1_partner=player) | Q(player2_partner=player))
        wins = qs.filter(winner=player).count()
        rows.append({"player": player, "wins": wins, "matches": player_matches.count(), "losses": player_matches.count() - wins})
    rows.sort(key=lambda row: (row["wins"], row["matches"], row["player"].display_name.lower()), reverse=True)
    for index, row in enumerate(rows, start=1):
        row["rank"] = index
    return rows


def build_player_stats(player):
    qs = matches_for_player(player).select_related("player1__user", "player2__user", "winner__user")
    total = qs.count()
    wins = qs.filter(winner=player).count()
    losses = total - wins
    ordered = list(qs.order_by("-played_at", "-id"))

    current_streak = 0
    for match in ordered:
        if match.winner_id == player.id:
            current_streak += 1
        else:
            break

    longest = 0
    running = 0
    for match in reversed(ordered):
        if match.winner_id == player.id:
            running += 1
            longest = max(longest, running)
        else:
            running = 0

    ranking = next((row["rank"] for row in leaderboard_for_period("all") if row["player"].id == player.id), None)
    today = timezone.localdate()
    month_qs = qs.filter(played_at__year=today.year, played_at__month=today.month)
    day_qs = qs.filter(played_at__date=today)

    return {
        "total_matches": total,
        "total_wins": wins,
        "total_losses": losses,
        "win_percentage": round((wins / total) * 100, 1) if total else 0,
        "current_rank": ranking or "-",
        "current_streak": current_streak,
        "longest_streak": longest,
        "last_matches": ordered[:5],
        "daily_matches": day_qs.count(),
        "daily_wins": day_qs.filter(winner=player).count(),
        "monthly_matches": month_qs.count(),
        "monthly_wins": month_qs.filter(winner=player).count(),
    }


def admin_dashboard_context():
    today = timezone.localdate()
    matches = Match.objects.select_related("player1__user", "player2__user", "winner__user")
    per_day = (
        Match.objects.annotate(day=TruncDate("played_at"))
        .values("day")
        .annotate(total=Count("id"))
        .order_by("day")[:30]
    )
    per_month = (
        Match.objects.annotate(month=TruncMonth("played_at"))
        .values("month")
        .annotate(total=Count("id"))
        .order_by("month")[:12]
    )
    leaderboard = leaderboard_for_period("all")
    return {
        "total_players": Player.objects.count(),
        "total_matches": Match.objects.count(),
        "matches_today": Match.objects.filter(played_at__date=today).count(),
        "active_players": Player.objects.filter(user__is_active=True).count(),
        "wins_today": Match.objects.filter(played_at__date=today, winner__isnull=False).count(),
        "recent_matches": matches[:10],
        "leaderboard": leaderboard[:10],
        "matches_per_day_labels": [row["day"].strftime("%b %d") for row in per_day],
        "matches_per_day_values": [row["total"] for row in per_day],
        "top_player_labels": [row["player"].display_name for row in leaderboard[:5]],
        "top_player_values": [row["wins"] for row in leaderboard[:5]],
        "monthly_labels": [row["month"].strftime("%b %Y") for row in per_month],
        "monthly_values": [row["total"] for row in per_month],
    }


def make_simple_pdf(lines):
    """Return a compact, valid PDF without external dependencies."""
    escaped = []
    for line in lines:
        safe = str(line).replace("\\", "\\\\").replace("(", "\\(").replace(")", "\\)")
        escaped.append(safe)
    text = "BT /F1 12 Tf 50 780 Td " + " T* ".join(f"({line}) Tj" for line in escaped) + " ET"
    objects = [
        "1 0 obj << /Type /Catalog /Pages 2 0 R >> endobj\n",
        "2 0 obj << /Type /Pages /Kids [3 0 R] /Count 1 >> endobj\n",
        "3 0 obj << /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] /Resources << /Font << /F1 4 0 R >> >> /Contents 5 0 R >> endobj\n",
        "4 0 obj << /Type /Font /Subtype /Type1 /BaseFont /Helvetica >> endobj\n",
        f"5 0 obj << /Length {len(text.encode('latin-1', 'replace'))} >> stream\n{text}\nendstream endobj\n",
    ]
    pdf = "%PDF-1.4\n"
    offsets = []
    for obj in objects:
        offsets.append(len(pdf.encode("latin-1")))
        pdf += obj
    xref_at = len(pdf.encode("latin-1"))
    pdf += f"xref\n0 {len(objects) + 1}\n0000000000 65535 f \n"
    for offset in offsets:
        pdf += f"{offset:010d} 00000 n \n"
    pdf += f"trailer << /Size {len(objects) + 1} /Root 1 0 R >>\nstartxref\n{xref_at}\n%%EOF"
    return pdf.encode("latin-1", "replace")
