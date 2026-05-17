from zoneinfo import ZoneInfo

_BOGOTA = ZoneInfo("America/Bogota")
_MEDALS = ["🥇", "🥈", "🥉"]

_NOT_REGISTERED = (
    "❌ No estás registrado.\n"
    "Usa /start para ver tu Telegram ID y compártelo con el administrador."
)


def _flag(iso2: str) -> str:
    if not iso2 or len(iso2) != 2:
        return "🏳"
    return "".join(chr(0x1F1E6 + ord(c) - ord("A")) for c in iso2.upper())


def _fmt_dt(dt) -> str:
    local = dt.astimezone(_BOGOTA)
    return f"{local.day} {local.strftime('%b')} {local.strftime('%H:%M')} (COT)"


def _get_participant(telegram_id: int):
    from apps.participants.exceptions import ParticipantException
    from apps.participants.services import ParticipantService

    try:
        return ParticipantService.get_by_telegram_id(telegram_id)
    except ParticipantException:
        return None


def dispatch(command: str, args: list, telegram_id: int) -> str:
    handlers = {
        "/start": handle_start,
        "/partidos": handle_partidos,
        "/pronostico": handle_pronostico,
        "/campeon": handle_campeon,
        "/goleador": handle_goleador,
        "/posiciones": handle_posiciones,
        "/mispronosticos": handle_mispronosticos,
    }
    handler = handlers.get(command)
    if not handler:
        return (
            "Comando no reconocido. Comandos disponibles:\n"
            "/partidos — próximos partidos\n"
            "/pronostico — pronosticar un partido\n"
            "/campeon — pronosticar el campeón\n"
            "/goleador — pronosticar el goleador\n"
            "/posiciones — tabla de posiciones\n"
            "/mispronosticos — mis pronósticos"
        )
    return handler(args, telegram_id)


def handle_start(args, telegram_id):
    participant = _get_participant(telegram_id)
    if participant:
        name = participant.user.get_full_name() or participant.user.username
        return (
            f"👋 ¡Hola, <b>{name}</b>! Ya estás registrado en la polla. ⚽\n\n"
            "Comandos disponibles:\n"
            "/partidos — ver próximos partidos\n"
            "/pronostico — pronosticar un partido\n"
            "/campeon — pronosticar el campeón\n"
            "/goleador — pronosticar el goleador\n"
            "/posiciones — ver tabla de posiciones\n"
            "/mispronosticos — ver tus pronósticos"
        )
    return (
        "👋 ¡Hola! No estás registrado aún en la polla.\n\n"
        f"Tu Telegram ID es: <code>{telegram_id}</code>\n"
        "Compártelo con el administrador para que te registre. ⚽"
    )


def handle_partidos(args, telegram_id):
    from apps.tournament.services import MatchService

    matches = list(MatchService.get_open_for_prediction()[:10])
    if not matches:
        return "✅ No hay partidos disponibles para pronosticar en este momento."

    lines = ["🗓 <b>Partidos disponibles para pronosticar:</b>"]
    for m in matches:
        home_f = _flag(m.home_team_code)
        away_f = _flag(m.away_team_code)
        lines.append(
            f"\n{home_f} {m.home_team} vs {away_f} {m.away_team}\n"
            f"📅 {_fmt_dt(m.match_datetime)} | ID: <code>{m.external_id}</code>"
        )

    lines.append(
        "\nPara pronosticar:\n"
        "<code>/pronostico &lt;id&gt; &lt;goles_local&gt; &lt;goles_visitante&gt;</code>\n"
        "Ejemplo: <code>/pronostico 461680 2 1</code>"
    )
    return "\n".join(lines)


def handle_pronostico(args, telegram_id):
    if len(args) != 3:
        return (
            "❌ Formato incorrecto.\n"
            "Uso: <code>/pronostico &lt;id&gt; &lt;goles_local&gt; &lt;goles_visitante&gt;</code>\n"
            "Ejemplo: <code>/pronostico 461680 2 1</code>"
        )

    match_id, home_str, away_str = args
    try:
        home_score, away_score = int(home_str), int(away_str)
    except ValueError:
        return "❌ Los goles deben ser números enteros."

    if home_score < 0 or away_score < 0:
        return "❌ Los goles no pueden ser negativos."

    participant = _get_participant(telegram_id)
    if not participant:
        return _NOT_REGISTERED

    from apps.predictions.exceptions import PredictionException
    from apps.predictions.services import MatchPredictionService
    from apps.tournament.exceptions import TournamentException
    from apps.tournament.services import MatchService

    try:
        match = MatchService.get_by_external_id(match_id)
    except TournamentException:
        return (
            f"❌ No encontré el partido con ID <code>{match_id}</code>.\n"
            "Usa /partidos para ver los IDs disponibles."
        )

    try:
        MatchPredictionService.submit(
            participant=participant,
            match=match,
            home_score=home_score,
            away_score=away_score,
        )
    except PredictionException as e:
        return f"❌ {e.detail['message']}"

    home_f = _flag(match.home_team_code)
    away_f = _flag(match.away_team_code)
    return (
        f"✅ Pronóstico guardado:\n"
        f"{home_f} {match.home_team} <b>{home_score} - {away_score}</b> {away_f} {match.away_team}"
    )


def handle_campeon(args, telegram_id):
    if not args:
        return (
            "❌ Uso: <code>/campeon &lt;nombre del equipo&gt;</code>\n"
            "Ejemplo: <code>/campeon Argentina</code>"
        )

    participant = _get_participant(telegram_id)
    if not participant:
        return _NOT_REGISTERED

    champion = " ".join(args)

    from apps.predictions.exceptions import PredictionException
    from apps.predictions.services import TournamentPredictionService

    try:
        TournamentPredictionService.submit_champion(participant=participant, champion=champion)
    except PredictionException as e:
        return f"❌ {e.detail['message']}"

    return f"✅ Campeón guardado: <b>{champion}</b>"


def handle_goleador(args, telegram_id):
    if not args:
        return (
            "❌ Uso: <code>/goleador &lt;nombre del jugador&gt;</code>\n"
            "Ejemplo: <code>/goleador Mbappé</code>"
        )

    participant = _get_participant(telegram_id)
    if not participant:
        return _NOT_REGISTERED

    top_scorer = " ".join(args)

    from apps.predictions.exceptions import PredictionException
    from apps.predictions.services import TournamentPredictionService

    try:
        TournamentPredictionService.submit_top_scorer(
            participant=participant, top_scorer=top_scorer
        )
    except PredictionException as e:
        return f"❌ {e.detail['message']}"

    return f"✅ Goleador guardado: <b>{top_scorer}</b>"


def handle_posiciones(args, telegram_id):
    from apps.participants.services import ParticipantService

    participants = list(ParticipantService.get_rankings())
    if not participants:
        return "🏆 No hay participantes registrados aún."

    lines = ["🏆 <b>Tabla de Posiciones</b>", ""]
    for i, p in enumerate(participants):
        medal = _MEDALS[i] if i < len(_MEDALS) else f"{i + 1}."
        name = p.user.get_full_name() or p.user.username
        lines.append(f"{medal} {name} — <b>{p.total_points} pts</b>")

    return "\n".join(lines)


def handle_mispronosticos(args, telegram_id):
    participant = _get_participant(telegram_id)
    if not participant:
        return _NOT_REGISTERED

    from apps.predictions.services import MatchPredictionService, TournamentPredictionService
    from apps.tournament.models import Match

    match_preds = list(MatchPredictionService.get_by_participant(participant))
    tournament_pred = TournamentPredictionService.get_by_participant(participant)

    if not match_preds and not tournament_pred:
        return "📋 Aún no tienes pronósticos registrados."

    lines = ["📋 <b>Tus pronósticos:</b>"]

    for pred in match_preds:
        m = pred.match
        home_f = _flag(m.home_team_code)
        away_f = _flag(m.away_team_code)
        lines.append(f"\n{home_f} {m.home_team} vs {away_f} {m.away_team}")
        if m.status == Match.Status.FINISHED:
            icon = "✅" if pred.points_earned > 0 else "❌"
            lines.append(f"↳ {pred.home_score}-{pred.away_score} | {icon} {pred.points_earned} pts")
        else:
            lines.append(f"↳ {pred.home_score}-{pred.away_score} | ⏳ pendiente")

    if tournament_pred and (tournament_pred.champion or tournament_pred.top_scorer):
        lines.append("\n🏆 <b>Pronósticos de torneo:</b>")
        if tournament_pred.champion:
            champ_pts = (
                f" ({tournament_pred.champion_points} pts)"
                if tournament_pred.champion_points
                else ""
            )
            lines.append(f"Campeón: {tournament_pred.champion}{champ_pts}")
        if tournament_pred.top_scorer:
            scorer_pts = (
                f" ({tournament_pred.top_scorer_points} pts)"
                if tournament_pred.top_scorer_points
                else ""
            )
            lines.append(f"Goleador: {tournament_pred.top_scorer}{scorer_pts}")

    return "\n".join(lines)
