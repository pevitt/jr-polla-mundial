from apps.bot.handlers import (
    dispatch,
    dispatch_button,
    handle_callback,
    handle_campeon_goleador,
    handle_mispronosticos,
    handle_posiciones,
    handle_start,
    handle_text_input,
)


def _text(reply) -> str:
    return reply["text"] if isinstance(reply, dict) else reply


class TestDispatch:
    def test_unknown_command_returns_hint(self):
        reply = dispatch("/unknown", [], 12345)
        assert "Comando no reconocido" in _text(reply)

    def test_dispatches_to_start(self, db):
        reply = dispatch("/start", [], 99999)
        assert "Telegram ID" in _text(reply) or "registrado" in _text(reply)


class TestHandleStart:
    def test_unregistered_user_sees_their_id(self, db):
        reply = handle_start([], 424242)
        assert isinstance(reply, dict)
        assert "424242" in reply["text"]
        assert "No estás registrado" in reply["text"]
        assert "reply_markup" in reply

    def test_registered_user_gets_welcome(self, participant):
        reply = handle_start([], 111222333)
        assert isinstance(reply, dict)
        assert "Juan" in reply["text"]
        assert "registrado" in reply["text"]
        assert "reply_markup" in reply


class TestHandlePartidos:
    def test_no_matches_returns_empty_message(self, db):
        reply = handle_mispronosticos([], 12345)
        assert "No estás registrado" in _text(reply)

    def test_shows_upcoming_matches(self, upcoming_match):
        from apps.bot.handlers import handle_partidos

        reply = handle_partidos([], 12345)
        assert isinstance(reply, dict)
        assert "Argentina" in reply["text"]
        assert "inline_keyboard" in reply["reply_markup"]

    def test_no_matches_available(self, db):
        from apps.bot.handlers import handle_partidos

        reply = handle_partidos([], 12345)
        assert "No hay partidos" in _text(reply)


class TestHandlePronostico:
    def test_wrong_args_shows_usage(self, db):
        from apps.bot.handlers import handle_pronostico

        reply = handle_pronostico(["461680", "2"], 12345)
        assert "Formato incorrecto" in _text(reply)

    def test_non_numeric_score_shows_error(self, db):
        from apps.bot.handlers import handle_pronostico

        reply = handle_pronostico(["461680", "dos", "uno"], 12345)
        assert "números enteros" in _text(reply)

    def test_unregistered_user_is_rejected(self, upcoming_match):
        from apps.bot.handlers import handle_pronostico

        reply = handle_pronostico(["461680", "2", "1"], 99999)
        assert "No estás registrado" in _text(reply)

    def test_unknown_match_id_shows_error(self, participant):
        from apps.bot.handlers import handle_pronostico

        reply = handle_pronostico(["000000", "2", "1"], 111222333)
        assert "No encontré" in _text(reply)

    def test_success_saves_prediction(self, participant, upcoming_match):
        from apps.bot.handlers import handle_pronostico
        from apps.predictions.models import MatchPrediction

        reply = handle_pronostico(["461680", "2", "1"], 111222333)
        assert "✅" in _text(reply)
        assert MatchPrediction.objects.filter(
            participant=participant, match=upcoming_match
        ).exists()


class TestHandleCampeon:
    def test_no_args_shows_usage(self, db):
        from apps.bot.handlers import handle_campeon

        reply = handle_campeon([], 12345)
        assert "Uso:" in _text(reply)

    def test_unregistered_user_is_rejected(self, tournament_config):
        from apps.bot.handlers import handle_campeon

        reply = handle_campeon(["Argentina"], 99999)
        assert "No estás registrado" in _text(reply)

    def test_success_saves_champion(self, participant, tournament_config):
        from apps.bot.handlers import handle_campeon
        from apps.predictions.models import TournamentPrediction

        reply = handle_campeon(["Argentina"], 111222333)
        assert "✅" in _text(reply)
        assert "Argentina" in _text(reply)
        pred = TournamentPrediction.objects.get(participant=participant)
        assert pred.champion == "Argentina"

    def test_multiword_team_name(self, participant, tournament_config):
        from apps.bot.handlers import handle_campeon
        from apps.predictions.models import TournamentPrediction

        handle_campeon(["Países", "Bajos"], 111222333)
        pred = TournamentPrediction.objects.get(participant=participant)
        assert pred.champion == "Países Bajos"


class TestHandleGoleador:
    def test_success_saves_top_scorer(self, participant, tournament_config):
        from apps.bot.handlers import handle_goleador
        from apps.predictions.models import TournamentPrediction

        reply = handle_goleador(["Mbappé"], 111222333)
        assert "✅" in _text(reply)
        pred = TournamentPrediction.objects.get(participant=participant)
        assert pred.top_scorer == "Mbappé"


class TestHandlePosiciones:
    def test_empty_returns_message(self, db):
        reply = handle_posiciones([], 12345)
        assert "No hay participantes" in _text(reply)

    def test_shows_rankings(self, participant, other_participant):
        from apps.participants.models import Participant

        Participant.objects.filter(pk=participant.pk).update(total_points=30)
        Participant.objects.filter(pk=other_participant.pk).update(total_points=10)

        reply = handle_posiciones([], 111222333)
        assert "Tabla de Posiciones" in _text(reply)
        assert "Juan" in _text(reply)
        assert "30" in _text(reply)


class TestHandleMisPronosticos:
    def test_unregistered_user_is_rejected(self, db):
        reply = handle_mispronosticos([], 99999)
        assert "No estás registrado" in _text(reply)

    def test_no_predictions_shows_empty_message(self, participant):
        reply = handle_mispronosticos([], 111222333)
        assert "no tienes pronósticos" in _text(reply)

    def test_shows_match_predictions(self, participant, finished_match):
        from apps.predictions.models import MatchPrediction

        MatchPrediction.objects.create(
            participant=participant,
            match=finished_match,
            home_score=2,
            away_score=0,
            points_earned=3,
        )
        reply = handle_mispronosticos([], 111222333)
        assert isinstance(reply, dict)
        assert "Francia" in reply["text"]
        assert "2-0" in reply["text"]
        assert "3 pts" in reply["text"]

    def test_open_match_has_edit_button(self, participant, upcoming_match):
        from apps.predictions.models import MatchPrediction

        MatchPrediction.objects.create(
            participant=participant,
            match=upcoming_match,
            home_score=1,
            away_score=0,
        )
        reply = handle_mispronosticos([], 111222333)
        assert isinstance(reply, dict)
        assert "reply_markup" in reply
        keyboard = reply["reply_markup"]["inline_keyboard"]
        assert any(
            btn["callback_data"] == f"predict:{upcoming_match.external_id}"
            for row in keyboard
            for btn in row
        )


class TestHandleCampeonGoleador:
    def test_shows_buttons(self, db):
        reply = handle_campeon_goleador([], 12345)
        assert isinstance(reply, dict)
        assert "inline_keyboard" in reply["reply_markup"]
        callbacks = [
            btn["callback_data"] for row in reply["reply_markup"]["inline_keyboard"] for btn in row
        ]
        assert "campeon" in callbacks
        assert "goleador" in callbacks

    def test_shows_existing_predictions(self, participant, tournament_config):
        from apps.predictions.models import TournamentPrediction

        TournamentPrediction.objects.create(
            participant=participant, champion="Brasil", top_scorer="Neymar"
        )
        reply = handle_campeon_goleador([], 111222333)
        assert "Brasil" in reply["text"]
        assert "Neymar" in reply["text"]


class TestHandleCallback:
    def test_predict_sets_session_and_asks_score(self, participant, upcoming_match):
        from apps.bot.models import BotSession

        reply = handle_callback(f"predict:{upcoming_match.external_id}", 111222333)
        assert "pronóstico" in reply.lower()
        assert BotSession.objects.filter(telegram_id=111222333).exists()

    def test_campeon_sets_session(self, participant):
        from apps.bot.models import BotSession

        reply = handle_callback("campeon", 111222333)
        assert "campeón" in reply.lower()
        session = BotSession.objects.get(telegram_id=111222333)
        assert session.action == BotSession.Action.CAMPEON

    def test_goleador_sets_session(self, participant):
        from apps.bot.models import BotSession

        reply = handle_callback("goleador", 111222333)
        assert "goleador" in reply.lower()
        session = BotSession.objects.get(telegram_id=111222333)
        assert session.action == BotSession.Action.GOLEADOR

    def test_unregistered_user_rejected_on_callback(self, upcoming_match):
        reply = handle_callback(f"predict:{upcoming_match.external_id}", 99999)
        assert "No estás registrado" in reply


class TestHandleTextInput:
    def test_no_session_returns_none(self, db):
        reply = handle_text_input("2 1", 99999)
        assert reply is None

    def test_score_input_saves_prediction(self, participant, upcoming_match):
        from apps.bot.models import BotSession
        from apps.predictions.models import MatchPrediction

        BotSession.objects.create(
            telegram_id=111222333,
            action=BotSession.Action.SCORE,
            match_external_id=upcoming_match.external_id,
        )
        reply = handle_text_input("2 1", 111222333)
        assert "✅" in _text(reply)
        assert MatchPrediction.objects.filter(
            participant=participant, match=upcoming_match
        ).exists()
        assert not BotSession.objects.filter(telegram_id=111222333).exists()

    def test_score_with_dash_format(self, participant, upcoming_match):
        from apps.bot.models import BotSession
        from apps.predictions.models import MatchPrediction

        BotSession.objects.create(
            telegram_id=111222333,
            action=BotSession.Action.SCORE,
            match_external_id=upcoming_match.external_id,
        )
        reply = handle_text_input("3-0", 111222333)
        assert "✅" in _text(reply)
        pred = MatchPrediction.objects.get(participant=participant, match=upcoming_match)
        assert pred.home_score == 3
        assert pred.away_score == 0

    def test_invalid_score_format(self, participant, upcoming_match):
        from apps.bot.models import BotSession

        BotSession.objects.create(
            telegram_id=111222333,
            action=BotSession.Action.SCORE,
            match_external_id=upcoming_match.external_id,
        )
        reply = handle_text_input("dos uno", 111222333)
        assert "❌" in reply

    def test_campeon_input_saves_champion(self, participant, tournament_config):
        from apps.bot.models import BotSession
        from apps.predictions.models import TournamentPrediction

        BotSession.objects.create(
            telegram_id=111222333,
            action=BotSession.Action.CAMPEON,
        )
        reply = handle_text_input("Argentina", 111222333)
        assert "✅" in reply
        pred = TournamentPrediction.objects.get(participant=participant)
        assert pred.champion == "Argentina"
        assert not BotSession.objects.filter(telegram_id=111222333).exists()

    def test_goleador_input_saves_top_scorer(self, participant, tournament_config):
        from apps.bot.models import BotSession
        from apps.predictions.models import TournamentPrediction

        BotSession.objects.create(
            telegram_id=111222333,
            action=BotSession.Action.GOLEADOR,
        )
        reply = handle_text_input("Mbappé", 111222333)
        assert "✅" in reply
        pred = TournamentPrediction.objects.get(participant=participant)
        assert pred.top_scorer == "Mbappé"


class TestDispatchButton:
    def test_routes_pronosticar_button(self, db):
        reply = dispatch_button("⚽ Pronosticar", 12345)
        assert reply is not None

    def test_unknown_label_returns_none(self, db):
        reply = dispatch_button("algo desconocido", 12345)
        assert reply is None
