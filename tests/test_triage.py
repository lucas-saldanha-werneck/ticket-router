from ticket_router.triage import normalize, triage


def test_normalize_drops_accents_and_punctuation():
    assert normalize("Cartão de CRÉDITO!") == "cartao de credito"


def test_clear_edr_ticket_is_routed_automatically():
    r = triage("EDR detectou malware no notebook", "arquivo em quarentena")
    assert r.queue == "edr" and not r.needs_human


def test_unknown_text_goes_to_human_in_other():
    r = triage("Pedido de novo monitor", "compra de equipamento")
    assert r.queue == "other" and r.needs_human


def test_close_scores_need_a_human():
    r = triage("Upload bloqueado no proxy", "arquivo com dados sensíveis")
    assert r.needs_human


def test_whole_word_match_only():
    # "ip" must not match inside "script"
    r = triage("Script de backup", "")
    assert r.scores["firewall"] == 0


def test_custom_rules_are_used():
    rules = {"a": {"banana": 5}, "b": {"maca": 5}}
    assert triage("banana", "", rules).queue == "a"
