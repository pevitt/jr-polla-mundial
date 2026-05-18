from collections import defaultdict
from zoneinfo import ZoneInfo

_BOGOTA = ZoneInfo("America/Bogota")
_MEDALS = ["🥇", "🥈", "🥉"]

_NOT_REGISTERED = (
    "❌ No estás registrado.\n"
    "Usa /start para ver tu Telegram ID y compártelo con el administrador."
)

_MAIN_KEYBOARD = {
    "keyboard": [
        ["⚽ Pronosticar", "📋 Mis pronósticos"],
        ["🏆 Posiciones", "🥇 Campeón / Goleador"],
    ],
    "resize_keyboard": True,
    "persistent": True,
}

_MENU_ROW = [{"text": "🏠 Menú", "callback_data": "menu"}]

_STAGE_DISPLAY = {
    "GROUP_STAGE": "Grupos",
    "ROUND_OF_16": "Octavos de Final",
    "QUARTER_FINALS": "Cuartos de Final",
    "SEMI_FINALS": "Semifinales",
    "THIRD_PLACE": "Tercer Lugar",
    "FINAL": "Final",
}


def _flag(iso2: str) -> str:
    if not iso2 or len(iso2) != 2:
        return "🏳"
    return "".join(chr(0x1F1E6 + ord(c) - ord("A")) for c in iso2.upper())


def _fmt_dt(dt) -> str:
    local = dt.astimezone(_BOGOTA)
    return f"{local.day} {local.strftime('%b')} {local.strftime('%H:%M')}"


def _stage_label(match) -> str:
    if match.stage == "GROUP_STAGE":
        suffix = match.group[-1] if match.group else ""
        return f"Grupo {suffix}" if suffix else "Grupos"
    return _STAGE_DISPLAY.get(match.stage, match.stage)


def _nav_row(labels: list, index: int, prefix: str) -> list:
    row = []
    if index > 0:
        row.append({"text": f"← {labels[index - 1]}", "callback_data": f"{prefix}:{index - 1}"})
    if index < len(labels) - 1:
        row.append({"text": f"{labels[index + 1]} →", "callback_data": f"{prefix}:{index + 1}"})
    return row


def _get_participant(telegram_id: int):
    from apps.participants.exceptions import ParticipantException
    from apps.participants.services import ParticipantService

    try:
        return ParticipantService.get_by_telegram_id(telegram_id)
    except ParticipantException:
        return None


# ── Partidos pagination helpers ───────────────────────────────────────────────


def _partidos_data(telegram_id):
    from apps.predictions.selectors import MatchPredictionSelector
    from apps.tournament.services import MatchService

    participant = _get_participant(telegram_id)
    matches = list(MatchService.get_open_for_prediction())

    existing_preds = {}
    if participant:
        preds = MatchPredictionSelector.get_by_participant(participant)
        existing_preds = {p.match_id: p for p in preds}

    groups = defaultdict(list)
    for m in matches:
        groups[_stage_label(m)].append(m)

    return groups, existing_preds


def _partidos_page(groups: dict, existing_preds: dict, index: int) -> dict:
    labels = list(groups.keys())
    label = labels[index]
    total = len(labels)

    text_lines = [f"⚽ <b>{label}</b>  ({index + 1} de {total})"]
    inline_buttons = []

    for m in groups[label]:
        home_f = _flag(m.home_team_code)
        away_f = _flag(m.away_team_code)
        text_lines.append(
            f"\n{home_f} {m.home_team} vs {away_f} {m.away_team} · {_fmt_dt(m.match_datetime)}"
        )
        pred = existing_preds.get(m.id)
        if pred:
            btn_text = f"{home_f} vs {away_f} · ✏️ {pred.home_score}-{pred.away_score}"
        else:
            btn_text = f"{home_f} vs {away_f} · ⚽ Pronosticar"
        inline_buttons.append([{"text": btn_text, "callback_data": f"predict:{m.external_id}"}])

    nav = _nav_row(labels, index, "partidos")
    if nav:
        inline_buttons.append(nav)
    inline_buttons.append(_MENU_ROW)

    return {"text": "\n".join(text_lines), "reply_markup": {"inline_keyboard": inline_buttons}}


# ── Mis pronósticos pagination helpers ───────────────────────────────────────


def _mispronosticos_pages(participant) -> list:
    from django.utils import timezone

    from apps.predictions.services import MatchPredictionService, TournamentPredictionService
    from apps.tournament.models import Match

    match_preds = list(MatchPredictionService.get_by_participant(participant))
    tournament_pred = TournamentPredictionService.get_by_participant(participant)

    # Group match predictions by stage/group label
    groups = defaultdict(list)
    for pred in match_preds:
        groups[_stage_label(pred.match)].append(pred)

    pages = []  # list of {"label": str, "text": str, "reply_markup": dict|None}

    for group_label, preds in groups.items():
        pages.append({"label": group_label, "preds": preds})

    has_torneo = tournament_pred and (tournament_pred.champion or tournament_pred.top_scorer)
    if has_torneo:
        pages.append({"label": "🏆 Torneo", "tournament_pred": tournament_pred})

    if not pages:
        return []

    labels = [p["label"] for p in pages]
    result = []

    for i, page in enumerate(pages):
        nav = _nav_row(labels, i, "mispronosticos")

        if page["label"] == "🏆 Torneo":
            pred = page["tournament_pred"]
            lines = [f"🏆 <b>Torneo</b>  ({i + 1} de {len(labels)})"]
            if pred.champion:
                champ_pts = f" ({pred.champion_points} pts)" if pred.champion_points else ""
                lines.append(f"\nCampeón: <b>{pred.champion}</b>{champ_pts}")
            if pred.top_scorer:
                scorer_pts = f" ({pred.top_scorer_points} pts)" if pred.top_scorer_points else ""
                lines.append(f"Goleador: <b>{pred.top_scorer}</b>{scorer_pts}")
            buttons = []
            if nav:
                buttons.append(nav)
            buttons.append(_MENU_ROW)
            result.append({"text": "\n".join(lines), "reply_markup": {"inline_keyboard": buttons}})
            continue

        lines = [f"📋 <b>{page['label']}</b>  ({i + 1} de {len(labels)})"]
        inline_buttons = []

        for pred in page["preds"]:
            m = pred.match
            home_f = _flag(m.home_team_code)
            away_f = _flag(m.away_team_code)
            lines.append(f"\n{home_f} {m.home_team} vs {away_f} {m.away_team}")
            if m.status == Match.Status.FINISHED:
                icon = "✅" if pred.points_earned > 0 else "❌"
                lines.append(
                    f"↳ {pred.home_score}-{pred.away_score} | {icon} {pred.points_earned} pts"
                )
            else:
                cutoff = m.match_datetime - timezone.timedelta(hours=1)
                lines.append(f"↳ {pred.home_score}-{pred.away_score} | ⏳ pendiente")
                if timezone.now() < cutoff:
                    inline_buttons.append(
                        [
                            {
                                "text": f"{home_f} vs {away_f} · ✏️ Editar",
                                "callback_data": f"predict:{m.external_id}",
                            }
                        ]
                    )

        if nav:
            inline_buttons.append(nav)
        inline_buttons.append(_MENU_ROW)

        result.append(
            {
                "text": "\n".join(lines),
                "reply_markup": {"inline_keyboard": inline_buttons},
            }
        )

    return result


# ── Handlers ──────────────────────────────────────────────────────────────────


def dispatch(command: str, args: list, telegram_id: int):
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
            "Comando no reconocido. Usa los botones del menú o:\n"
            "/posiciones — tabla de posiciones\n"
            "/mispronosticos — tus pronósticos"
        )
    return handler(args, telegram_id)


def dispatch_button(label: str, telegram_id: int):
    button_map = {
        "⚽ Pronosticar": lambda: handle_partidos([], telegram_id),
        "📋 Mis pronósticos": lambda: handle_mispronosticos([], telegram_id),
        "🏆 Posiciones": lambda: handle_posiciones([], telegram_id),
        "🥇 Campeón / Goleador": lambda: handle_campeon_goleador([], telegram_id),
    }
    handler = button_map.get(label)
    return handler() if handler else None


def handle_start(args, telegram_id):
    participant = _get_participant(telegram_id)
    if participant:
        name = participant.user.get_full_name() or participant.user.username
        text = (
            f"👋 ¡Hola, <b>{name}</b>! Ya estás registrado en la polla. ⚽\n\n" "¿Qué querés hacer?"
        )
    else:
        text = (
            "👋 ¡Hola! No estás registrado aún en la polla.\n\n"
            f"Tu Telegram ID es: <code>{telegram_id}</code>\n"
            "Compártelo con el administrador para que te registre. ⚽"
        )
    return {"text": text, "reply_markup": _MAIN_KEYBOARD}


def handle_partidos(args, telegram_id):
    groups, existing_preds = _partidos_data(telegram_id)
    if not groups:
        return "✅ No hay partidos disponibles para pronosticar en este momento."
    return _partidos_page(groups, existing_preds, 0)


def handle_pronostico(args, telegram_id):
    if len(args) != 3:
        return (
            "❌ Formato incorrecto.\n"
            "Uso: <code>/pronostico &lt;id&gt; &lt;goles_local&gt; &lt;goles_visitante&gt;</code>\n"
            "O usa el botón ⚽ <b>Pronosticar</b> del menú."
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
            "Usa ⚽ <b>Pronosticar</b> para ver los partidos disponibles."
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
        f"{home_f} {match.home_team} <b>{home_score} - {away_score}</b>"
        f" {away_f} {match.away_team}"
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

    pages = _mispronosticos_pages(participant)
    if not pages:
        return "📋 Aún no tienes pronósticos registrados."

    page = pages[0]
    return {"text": page["text"], "reply_markup": page["reply_markup"]}


def handle_campeon_goleador(args, telegram_id):
    participant = _get_participant(telegram_id)

    lines = ["🥇 <b>Pronósticos de Torneo</b>"]

    if participant:
        from apps.predictions.services import TournamentPredictionService

        pred = TournamentPredictionService.get_by_participant(participant)
        if pred:
            if pred.champion:
                champ_pts = f" ({pred.champion_points} pts)" if pred.champion_points else ""
                lines.append(f"\nCampeón: <b>{pred.champion}</b>{champ_pts}")
            else:
                lines.append("\nCampeón: <i>sin pronóstico</i>")
            if pred.top_scorer:
                scorer_pts = f" ({pred.top_scorer_points} pts)" if pred.top_scorer_points else ""
                lines.append(f"Goleador: <b>{pred.top_scorer}</b>{scorer_pts}")
            else:
                lines.append("Goleador: <i>sin pronóstico</i>")
        else:
            lines.append("\nAún no tienes pronósticos de torneo.")

    lines.append("\n¿Qué querés pronosticar?")

    return {
        "text": "\n".join(lines),
        "reply_markup": {
            "inline_keyboard": [
                [
                    {"text": "🏆 Campeón", "callback_data": "campeon"},
                    {"text": "⚽ Goleador", "callback_data": "goleador"},
                ],
                _MENU_ROW,
            ]
        },
    }


def handle_callback(data: str, telegram_id: int, chat_id: str = None, message_id: int = None):
    from .services import BotSessionService

    # ── Partidos navigation ───────────────────────────────────────────────────
    if data.startswith("partidos:"):
        index = int(data.split(":")[1])
        groups, existing_preds = _partidos_data(telegram_id)
        if not groups or index >= len(groups):
            return None
        page = _partidos_page(groups, existing_preds, index)
        return {"action": "edit", "text": page["text"], "reply_markup": page.get("reply_markup")}

    # ── Mis pronósticos navigation ────────────────────────────────────────────
    if data.startswith("mispronosticos:"):
        index = int(data.split(":")[1])
        participant = _get_participant(telegram_id)
        if not participant:
            return _NOT_REGISTERED
        pages = _mispronosticos_pages(participant)
        if not pages or index >= len(pages):
            return None
        page = pages[index]
        return {"action": "edit", "text": page["text"], "reply_markup": page.get("reply_markup")}

    # ── Main menu ─────────────────────────────────────────────────────────────
    if data == "menu":
        return handle_start([], telegram_id)

    # ── Tournament predictions ────────────────────────────────────────────────
    if data == "campeon":
        participant = _get_participant(telegram_id)
        if not participant:
            return _NOT_REGISTERED
        BotSessionService.set_campeon_session(telegram_id)
        return "🏆 ¿Cuál es tu equipo campeón?\nEscribe el nombre:"

    if data == "goleador":
        participant = _get_participant(telegram_id)
        if not participant:
            return _NOT_REGISTERED
        BotSessionService.set_goleador_session(telegram_id)
        return "⚽ ¿Cuál es tu goleador?\nEscribe el nombre del jugador:"

    # ── Match prediction ──────────────────────────────────────────────────────
    if data.startswith("predict:"):
        external_id = data.split(":", 1)[1]
        participant = _get_participant(telegram_id)
        if not participant:
            return _NOT_REGISTERED

        from django.utils import timezone

        from apps.tournament.exceptions import TournamentException
        from apps.tournament.models import Match
        from apps.tournament.services import MatchService

        try:
            match = MatchService.get_by_external_id(external_id)
        except TournamentException:
            return "❌ Partido no encontrado."

        if match.status == Match.Status.FINISHED:
            return "❌ Este partido ya terminó."

        cutoff = match.match_datetime - timezone.timedelta(hours=1)
        if timezone.now() >= cutoff:
            return "❌ Ya cerró el tiempo para pronosticar este partido."

        BotSessionService.set_score_session(telegram_id, external_id)
        home_f = _flag(match.home_team_code)
        away_f = _flag(match.away_team_code)
        return (
            f"⚽ {home_f} <b>{match.home_team}</b> vs {away_f} <b>{match.away_team}</b>\n"
            f"📅 {_fmt_dt(match.match_datetime)} (COT)\n\n"
            "¿Cuál es tu pronóstico?\n"
            "Escribe el marcador: <code>goles_local goles_visitante</code>\n"
            "Ejemplo: <code>2 1</code>"
        )

    return None


def handle_text_input(text: str, telegram_id: int):
    from .models import BotSession
    from .services import BotSessionService

    session = BotSessionService.get_session(telegram_id)
    if not session:
        return None

    if session.action == BotSession.Action.SCORE:
        parts = text.replace("-", " ").split()
        if len(parts) != 2:
            return (
                "❌ Formato incorrecto.\n"
                "Escribe el marcador así: <code>2 1</code> (local visitante)"
            )
        try:
            home_score, away_score = int(parts[0]), int(parts[1])
        except ValueError:
            return "❌ Los goles deben ser números enteros."
        if home_score < 0 or away_score < 0:
            return "❌ Los goles no pueden ser negativos."

        participant = _get_participant(telegram_id)
        if not participant:
            BotSessionService.clear_session(telegram_id)
            return _NOT_REGISTERED

        from apps.predictions.exceptions import PredictionException
        from apps.predictions.services import MatchPredictionService
        from apps.tournament.exceptions import TournamentException
        from apps.tournament.services import MatchService

        try:
            match = MatchService.get_by_external_id(session.match_external_id)
        except TournamentException:
            BotSessionService.clear_session(telegram_id)
            return "❌ Partido no encontrado."

        try:
            MatchPredictionService.submit(
                participant=participant,
                match=match,
                home_score=home_score,
                away_score=away_score,
            )
        except PredictionException as e:
            BotSessionService.clear_session(telegram_id)
            return f"❌ {e.detail['message']}"

        BotSessionService.clear_session(telegram_id)
        home_f = _flag(match.home_team_code)
        away_f = _flag(match.away_team_code)
        confirm_text = (
            f"✅ Pronóstico guardado:\n"
            f"{home_f} {match.home_team} <b>{home_score} - {away_score}</b>"
            f" {away_f} {match.away_team}"
        )
        groups, existing_preds = _partidos_data(telegram_id)
        if not groups:
            return confirm_text
        stage = _stage_label(match)
        labels = list(groups.keys())
        index = labels.index(stage) if stage in labels else 0
        page = _partidos_page(groups, existing_preds, index)
        return {
            "text": confirm_text + "\n\n" + page["text"],
            "reply_markup": page["reply_markup"],
        }

    if session.action == BotSession.Action.CAMPEON:
        participant = _get_participant(telegram_id)
        if not participant:
            BotSessionService.clear_session(telegram_id)
            return _NOT_REGISTERED

        from apps.predictions.exceptions import PredictionException
        from apps.predictions.services import TournamentPredictionService

        try:
            TournamentPredictionService.submit_champion(
                participant=participant, champion=text.strip()
            )
        except PredictionException as e:
            BotSessionService.clear_session(telegram_id)
            return f"❌ {e.detail['message']}"

        BotSessionService.clear_session(telegram_id)
        return f"✅ Campeón guardado: <b>{text.strip()}</b>"

    if session.action == BotSession.Action.GOLEADOR:
        participant = _get_participant(telegram_id)
        if not participant:
            BotSessionService.clear_session(telegram_id)
            return _NOT_REGISTERED

        from apps.predictions.exceptions import PredictionException
        from apps.predictions.services import TournamentPredictionService

        try:
            TournamentPredictionService.submit_top_scorer(
                participant=participant, top_scorer=text.strip()
            )
        except PredictionException as e:
            BotSessionService.clear_session(telegram_id)
            return f"❌ {e.detail['message']}"

        BotSessionService.clear_session(telegram_id)
        return f"✅ Goleador guardado: <b>{text.strip()}</b>"

    return None
