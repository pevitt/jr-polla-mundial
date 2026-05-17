from apps.bot.handlers import dispatch, handle_mispronosticos, handle_posiciones, handle_start


class TestDispatch:
    def test_unknown_command_returns_hint(self):
        reply = dispatch("/unknown", [], 12345)
        assert "Comando no reconocido" in reply
        assert "/partidos" in reply

    def test_dispatches_to_start(self, db):
        reply = dispatch("/start", [], 99999)
        assert "Telegram ID" in reply or "registrado" in reply


class TestHandleStart:
    def test_unregistered_user_sees_their_id(self, db):
        reply = handle_start([], 424242)
        assert "424242" in reply
        assert "No estás registrado" in reply

    def test_registered_user_gets_welcome(self, participant):
        reply = handle_start([], 111222333)
        assert "Juan" in reply
        assert "registrado" in reply


class TestHandlePartidos:
    def test_no_matches_returns_empty_message(self, db):
        from apps.bot.handlers import handle_partidos

        reply = handle_partidos([], 12345)
        assert "No hay partidos" in reply

    def test_shows_upcoming_matches(self, upcoming_match):
        from apps.bot.handlers import handle_partidos

        reply = handle_partidos([], 12345)
        assert "Argentina" in reply
        assert "461680" in reply
        assert "/pronostico" in reply


class TestHandlePronostico:
    def test_wrong_args_shows_usage(self, db):
        from apps.bot.handlers import handle_pronostico

        reply = handle_pronostico(["461680", "2"], 12345)
        assert "Formato incorrecto" in reply

    def test_non_numeric_score_shows_error(self, db):
        from apps.bot.handlers import handle_pronostico

        reply = handle_pronostico(["461680", "dos", "uno"], 12345)
        assert "números enteros" in reply

    def test_unregistered_user_is_rejected(self, upcoming_match):
        from apps.bot.handlers import handle_pronostico

        reply = handle_pronostico(["461680", "2", "1"], 99999)
        assert "No estás registrado" in reply

    def test_unknown_match_id_shows_error(self, participant):
        from apps.bot.handlers import handle_pronostico

        reply = handle_pronostico(["000000", "2", "1"], 111222333)
        assert "No encontré" in reply

    def test_success_saves_prediction(self, participant, upcoming_match):
        from apps.bot.handlers import handle_pronostico
        from apps.predictions.models import MatchPrediction

        reply = handle_pronostico(["461680", "2", "1"], 111222333)
        assert "✅" in reply
        assert MatchPrediction.objects.filter(
            participant=participant, match=upcoming_match
        ).exists()


class TestHandleCampeon:
    def test_no_args_shows_usage(self, db):
        from apps.bot.handlers import handle_campeon

        reply = handle_campeon([], 12345)
        assert "Uso:" in reply

    def test_unregistered_user_is_rejected(self, tournament_config):
        from apps.bot.handlers import handle_campeon

        reply = handle_campeon(["Argentina"], 99999)
        assert "No estás registrado" in reply

    def test_success_saves_champion(self, participant, tournament_config):
        from apps.bot.handlers import handle_campeon
        from apps.predictions.models import TournamentPrediction

        reply = handle_campeon(["Argentina"], 111222333)
        assert "✅" in reply
        assert "Argentina" in reply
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
        assert "✅" in reply
        pred = TournamentPrediction.objects.get(participant=participant)
        assert pred.top_scorer == "Mbappé"


class TestHandlePosiciones:
    def test_empty_returns_message(self, db):
        reply = handle_posiciones([], 12345)
        assert "No hay participantes" in reply

    def test_shows_rankings(self, participant, other_participant):
        from apps.participants.models import Participant

        Participant.objects.filter(pk=participant.pk).update(total_points=30)
        Participant.objects.filter(pk=other_participant.pk).update(total_points=10)

        reply = handle_posiciones([], 111222333)
        assert "Tabla de Posiciones" in reply
        assert "Juan" in reply
        assert "30" in reply


class TestHandleMisPronosticos:
    def test_unregistered_user_is_rejected(self, db):
        reply = handle_mispronosticos([], 99999)
        assert "No estás registrado" in reply

    def test_no_predictions_shows_empty_message(self, participant):
        reply = handle_mispronosticos([], 111222333)
        assert "no tienes pronósticos" in reply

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
        assert "Francia" in reply
        assert "2-0" in reply
        assert "3 pts" in reply
