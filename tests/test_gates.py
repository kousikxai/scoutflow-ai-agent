"""Mock-based unit tests for the SCOUTFLOW AI safety gates.

No network, no credentials. Run:  python3 -m unittest discover -s tests -v
"""
import copy
import json
import sys
import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

from scoutflow_core import (  # noqa: E402
    candidate_keys, classify_reply, find_duplicate, followup_gate, idempotency_key,
    is_suppressed, normalize_domain, send_gate, similarity, validate_demo, validate_message,
)

UTC = timezone.utc


def live_config():
    cfg = json.loads((ROOT / "templates/agency-config.example.json").read_text())
    cfg["automation"] = {"mode": "auto_send", "paused": False}
    cfg["compliance"]["legal_acknowledged"] = True
    return cfg


# Wednesday 2026-12-02 11:00 America/New_York == 16:00 UTC
IN_WINDOW = datetime(2026, 12, 2, 16, 0, tzinfo=UTC)
STATE_OK = {"integrations_ok": True, "email_send_verified": True, "sent_today": 0}


def lead(**kw):
    base = {
        "email": "owner@cafe-example.com", "country": "United States", "category": "Restaurants",
        "status": "qualified", "initial_sent_at": None, "send_failures": 0, "keys": [],
    }
    base.update(kw)
    return base


class TestDedupe(unittest.TestCase):
    def test_domain_normalisation(self):
        self.assertEqual(normalize_domain("https://www.Example.com/path?x=1"), "example.com")
        self.assertEqual(normalize_domain("owner@Example.com"), "example.com")
        self.assertIsNone(normalize_domain(""))

    def test_duplicate_by_any_key(self):
        existing = [{"id": 1, "keys": candidate_keys(place_id="P1", website="https://a.com", name="A", city="X")}]
        self.assertEqual(find_duplicate(candidate_keys(website="http://www.a.com/"), existing)["id"], 1)
        self.assertEqual(find_duplicate(candidate_keys(place_id="P1"), existing)["id"], 1)
        self.assertIsNone(find_duplicate(candidate_keys(website="https://b.com"), existing))

    def test_social_urls_do_not_merge_leads(self):
        k1 = candidate_keys(website="https://facebook.com/bakery-one", name="Bakery One", city="Austin")
        k2 = candidate_keys(website="https://facebook.com/bakery-two", name="Bakery Two", city="Austin")
        self.assertFalse(set(k1) & set(k2))

    def test_name_city_fallback_and_phone(self):
        a = candidate_keys(name="Joe's Cafe", city="Austin", country="US", phone="+1 (512) 555-0100")
        b = candidate_keys(name="Joe's  Cafe", city="austin", country="us")
        self.assertTrue(set(a) & set(b))
        c = candidate_keys(phone="+15125550100")
        self.assertTrue(set(a) & set(c))

    def test_idempotency_key_stable(self):
        self.assertEqual(idempotency_key("domain:a.com", "initial", 0), idempotency_key("domain:a.com", "initial", 0))
        self.assertNotEqual(idempotency_key("domain:a.com", "initial", 0), idempotency_key("domain:a.com", "followup", 1))


class TestSuppression(unittest.TestCase):
    def test_email_and_domain(self):
        sup = [{"email": "x@biz.com"}, {"domain": "other.com"}]
        self.assertTrue(is_suppressed("X@Biz.com", sup))
        self.assertTrue(is_suppressed("anyone@other.com", sup))
        self.assertFalse(is_suppressed("y@biz.com", sup))

    def test_free_mail_domain_entry_never_blocks_everyone(self):
        self.assertFalse(is_suppressed("a@gmail.com", [{"domain": "gmail.com"}]))

    def test_invalid_email_fails_closed(self):
        self.assertTrue(is_suppressed("", []))
        self.assertTrue(is_suppressed("not-an-email", []))


class TestSendGate(unittest.TestCase):
    def test_happy_path(self):
        r = send_gate(live_config(), lead(), STATE_OK, IN_WINDOW, [])
        self.assertTrue(r.allowed, r.reasons)

    def test_example_config_is_blocked_by_default(self):
        cfg = json.loads((ROOT / "templates/agency-config.example.json").read_text())
        r = send_gate(cfg, lead(), STATE_OK, IN_WINDOW, [])
        self.assertFalse(r.allowed)
        self.assertIn("automation_paused", r.reasons)
        self.assertIn("legal_not_acknowledged", r.reasons)

    def test_pause_flag_blocks(self):
        cfg = live_config(); cfg["automation"]["paused"] = True
        self.assertIn("automation_paused", send_gate(cfg, lead(), STATE_OK, IN_WINDOW, []).reasons)

    def test_missing_integrations_and_send_capability(self):
        st = dict(STATE_OK, integrations_ok=False, email_send_verified=False)
        r = send_gate(live_config(), lead(), st, IN_WINDOW, [])
        self.assertIn("required_integration_unavailable", r.reasons)
        self.assertIn("email_send_capability_unverified", r.reasons)

    def test_missing_state_keys_fail_closed(self):
        self.assertFalse(send_gate(live_config(), lead(), {}, IN_WINDOW, []).allowed)

    def test_daily_limit(self):
        st = dict(STATE_OK, sent_today=20)
        self.assertIn("daily_limit_reached", send_gate(live_config(), lead(), st, IN_WINDOW, []).reasons)

    def test_outside_window_and_weekend(self):
        early = datetime(2026, 12, 2, 12, 0, tzinfo=UTC)      # 07:00 New York
        self.assertIn("outside_send_window", send_gate(live_config(), lead(), STATE_OK, early, []).reasons)
        saturday = datetime(2026, 12, 5, 16, 0, tzinfo=UTC)
        self.assertIn("outside_send_window", send_gate(live_config(), lead(), STATE_OK, saturday, []).reasons)

    def test_bad_timezone_fails_closed(self):
        cfg = live_config(); cfg["schedule"]["timezone"] = "Mars/Olympus"
        self.assertIn("outside_send_window", send_gate(cfg, lead(), STATE_OK, IN_WINDOW, []).reasons)

    def test_region_and_category_rules(self):
        self.assertIn("region_not_allowed", send_gate(live_config(), lead(country="France"), STATE_OK, IN_WINDOW, []).reasons)
        self.assertIn("category_excluded", send_gate(live_config(), lead(category="Gambling"), STATE_OK, IN_WINDOW, []).reasons)
        self.assertIn("category_not_targeted", send_gate(live_config(), lead(category="Law firms"), STATE_OK, IN_WINDOW, []).reasons)

    def test_no_regions_configured_blocks(self):
        cfg = live_config(); cfg["targeting"]["regions"] = []
        self.assertIn("no_allowed_regions_configured", send_gate(cfg, lead(), STATE_OK, IN_WINDOW, []).reasons)

    def test_suppressed_recipient(self):
        r = send_gate(live_config(), lead(), STATE_OK, IN_WINDOW, [{"email": "owner@cafe-example.com"}])
        self.assertIn("suppressed_or_invalid_email", r.reasons)

    def test_duplicate_initial_outreach(self):
        r = send_gate(live_config(), lead(initial_sent_at=IN_WINDOW - timedelta(days=1)), STATE_OK, IN_WINDOW, [])
        self.assertIn("duplicate_initial_outreach", r.reasons)

    def test_terminal_status_and_retry_limit(self):
        for st in ("unsubscribed", "not_interested", "needs_review", "bounced"):
            self.assertIn("lead_in_terminal_status", send_gate(live_config(), lead(status=st), STATE_OK, IN_WINDOW, []).reasons)
        self.assertIn("retry_limit_reached", send_gate(live_config(), lead(send_failures=3), STATE_OK, IN_WINDOW, []).reasons)

    def test_missing_postal_address_blocks(self):
        cfg = live_config(); cfg["compliance"]["sender_postal_address"] = ""
        self.assertIn("missing_sender_postal_address", send_gate(cfg, lead(), STATE_OK, IN_WINDOW, []).reasons)


class TestFollowupGate(unittest.TestCase):
    def fu_lead(self, **kw):
        base = lead(initial_sent_at=IN_WINDOW - timedelta(days=4), last_sent_at=IN_WINDOW - timedelta(days=4),
                    followups_sent=0, replied=False, status="contacted")
        base.update(kw)
        return base

    def test_first_followup_allowed_after_interval(self):
        r = followup_gate(live_config(), self.fu_lead(), STATE_OK, IN_WINDOW, [])
        self.assertTrue(r.allowed, r.reasons)

    def test_interval_not_elapsed(self):
        l = self.fu_lead(last_sent_at=IN_WINDOW - timedelta(days=1))
        self.assertIn("interval_not_elapsed", followup_gate(live_config(), l, STATE_OK, IN_WINDOW, []).reasons)

    def test_second_interval_is_seven_days(self):
        l = self.fu_lead(followups_sent=1, last_sent_at=IN_WINDOW - timedelta(days=5))
        self.assertIn("interval_not_elapsed", followup_gate(live_config(), l, STATE_OK, IN_WINDOW, []).reasons)
        l = self.fu_lead(followups_sent=1, last_sent_at=IN_WINDOW - timedelta(days=7))
        self.assertTrue(followup_gate(live_config(), l, STATE_OK, IN_WINDOW, []).allowed)

    def test_max_followups(self):
        l = self.fu_lead(followups_sent=2, last_sent_at=IN_WINDOW - timedelta(days=30))
        self.assertIn("followup_limit_reached", followup_gate(live_config(), l, STATE_OK, IN_WINDOW, []).reasons)

    def test_replied_blocks(self):
        self.assertIn("prospect_replied", followup_gate(live_config(), self.fu_lead(replied=True), STATE_OK, IN_WINDOW, []).reasons)

    def test_opt_out_and_negative_status_block(self):
        r = followup_gate(live_config(), self.fu_lead(status="unsubscribed"), STATE_OK, IN_WINDOW, [{"email": "owner@cafe-example.com"}])
        self.assertIn("suppressed_or_invalid_email", r.reasons)
        self.assertIn("lead_in_terminal_status", r.reasons)
        r = followup_gate(live_config(), self.fu_lead(status="not_interested"), STATE_OK, IN_WINDOW, [])
        self.assertIn("lead_in_terminal_status", r.reasons)

    def test_paused_campaign_blocks(self):
        cfg = live_config(); cfg["automation"]["paused"] = True
        self.assertIn("automation_paused", followup_gate(cfg, self.fu_lead(), STATE_OK, IN_WINDOW, []).reasons)

    def test_no_initial_email_blocks(self):
        l = self.fu_lead(initial_sent_at=None)
        self.assertIn("no_initial_email_sent", followup_gate(live_config(), l, STATE_OK, IN_WINDOW, []).reasons)


GOOD_BODY = (
    "Hi there,\n\nI built a concept demo of what a new site for Cafe Example could look like: https://demo.example.vercel.app\n"
    "It is a concept demo, not your official website.\n\nExample Web Studio\n123 Example Street, Example City, EX 00000, USA\n\n"
    "If you'd rather not hear from us again, just reply \"unsubscribe\" and I'll stop right away."
)


class TestMessageValidation(unittest.TestCase):
    def test_good_message(self):
        r = validate_message("A concept website for Cafe Example", GOOD_BODY, live_config(), "https://demo.example.vercel.app")
        self.assertTrue(r.allowed, r.reasons)

    def test_missing_opt_out_and_address(self):
        r = validate_message("Hello", "Hi, check this out. Example Web Studio", live_config())
        self.assertIn("missing_opt_out_line", r.reasons)
        self.assertIn("missing_postal_address_in_message", r.reasons)

    def test_deceptive_subject_and_claims(self):
        r = validate_message("Re: our call", GOOD_BODY + "\nWe guarantee more customers.", live_config())
        self.assertIn("deceptive_reply_or_forward_prefix", r.reasons)
        self.assertIn("unsupported_claim", r.reasons)

    def test_demo_must_be_labelled_and_linked(self):
        body = GOOD_BODY.replace("It is a concept demo, not your official website.", "")
        body = body.replace("concept demo of", "preview of")
        r = validate_message("Idea", body, live_config(), "https://demo.example.vercel.app")
        self.assertIn("demo_not_labelled_as_demo", r.reasons)
        r = validate_message("Idea", GOOD_BODY, live_config(), "https://other.vercel.app")
        self.assertIn("demo_link_missing", r.reasons)

    def test_banned_phrase(self):
        r = validate_message("Idea", GOOD_BODY + "\nAct now!", live_config())
        self.assertIn("banned_phrase:act now", r.reasons)


DEMO_OK = """<!doctype html><html><head><title>Cafe Example concept</title>
<meta name="viewport" content="width=device-width, initial-scale=1"><style>body{color:#112233}</style></head>
<body><div>Concept demo prepared by Example Web Studio, not the official website of Cafe Example.</div>
<h1>Cafe Example</h1><p>Fresh coffee and pastries baked every morning.</p></body></html>"""


class TestDemoValidation(unittest.TestCase):
    def test_valid_demo(self):
        r = validate_demo(DEMO_OK, "Cafe Example")
        self.assertTrue(r.allowed, r.reasons)

    def test_missing_viewport_disclaimer_and_name(self):
        bad = "<html><head><title>x</title></head><body>hello lorem ipsum</body></html>"
        r = validate_demo(bad, "Cafe Example")
        for reason in ("missing_viewport_meta", "missing_demo_disclaimer", "business_name_missing", "lorem_ipsum_present"):
            self.assertIn(reason, r.reasons)

    def test_secret_in_demo_blocked(self):
        fake_value = "abcd1234" * 3  # built at runtime so no secret-like literal is committed
        leaky = DEMO_OK.replace("</body>", '<script>const apiKey = "' + fake_value + '";</script></body>')
        self.assertIn("secret_like_string_in_demo", validate_demo(leaky, "Cafe Example").reasons)

    def test_uniqueness(self):
        other = DEMO_OK.replace("Cafe Example", "Glow Salon").replace("#112233", "#aa5500").replace(
            "Fresh coffee and pastries baked every morning.", "Cuts, colour and styling by appointment with senior stylists.")
        self.assertGreaterEqual(similarity(DEMO_OK, DEMO_OK), 0.99)
        self.assertLess(similarity(DEMO_OK, other), 0.8)


class TestReplyClassification(unittest.TestCase):
    def cat(self, text):
        return classify_reply(text)

    def test_unsubscribe_is_suppressed_and_not_answered(self):
        for t in ("Please unsubscribe me", "Stop emailing me.", "remove me from your list", "Do not contact us again"):
            r = self.cat(t)
            self.assertEqual(r.category, "Unsubscribe / Do not contact", t)
            self.assertTrue(r.suppress)
            self.assertFalse(r.auto_reply_allowed)

    def test_not_interested_suppresses(self):
        r = self.cat("Thanks but we're not interested.")
        self.assertEqual(r.category, "Not interested")
        self.assertTrue(r.suppress)
        self.assertFalse(r.auto_reply_allowed)

    def test_not_interested_beats_interested_keyword(self):
        self.assertEqual(self.cat("We are not interested in pricing or anything else").category, "Not interested")

    def test_legal_goes_to_review(self):
        r = self.cat("This is spam and I will report you to my lawyer.")
        self.assertTrue(r.review_required)
        self.assertFalse(r.auto_reply_allowed)
        self.assertTrue(r.suppress)

    def test_pricing_portfolio_meeting(self):
        self.assertEqual(self.cat("How much would a 5 page site cost?").category, "Wants pricing")
        self.assertEqual(self.cat("Do you have a portfolio or past projects?").category, "Wants portfolio")
        self.assertEqual(self.cat("Can we set up a call tomorrow?").category, "Wants a meeting")
        for t in ("How much would a 5 page site cost?", "Can we set up a call tomorrow?"):
            self.assertTrue(self.cat(t).auto_reply_allowed)

    def test_interested_and_questions(self):
        self.assertEqual(self.cat("Looks great, tell me more").category, "Interested")
        self.assertEqual(self.cat("Do you also handle hosting?").category, "Asking questions")

    def test_not_now_wrong_contact(self):
        self.assertEqual(self.cat("Not now, maybe next quarter").category, "Not now")
        self.assertEqual(self.cat("I'm not the right person, I left the company").category, "Wrong contact")

    def test_autoresponder_is_ignored(self):
        r = self.cat("Automatic reply: I am out of office until Monday")
        self.assertEqual(r.category, "Other")
        self.assertFalse(r.auto_reply_allowed)
        self.assertFalse(r.review_required)

    def test_unclassified_and_empty_go_to_review(self):
        self.assertTrue(self.cat("ok").review_required)
        self.assertTrue(self.cat("").review_required)

    def test_unsubscribe_with_legal_language_flags_review(self):
        r = self.cat("Unsubscribe me or I'll contact my attorney")
        self.assertEqual(r.category, "Unsubscribe / Do not contact")
        self.assertTrue(r.review_required)


class TestSecretsAndConfig(unittest.TestCase):
    def test_example_config_ships_paused(self):
        cfg = json.loads((ROOT / "templates/agency-config.example.json").read_text())
        self.assertTrue(cfg["automation"]["paused"])
        self.assertNotEqual(cfg["automation"]["mode"], "auto_send")
        self.assertFalse(cfg["compliance"]["legal_acknowledged"])

    def test_config_has_no_secret_fields(self):
        cfg = json.loads((ROOT / "templates/agency-config.example.json").read_text())

        def keys(node):
            if isinstance(node, dict):
                for k, v in node.items():
                    yield k.lower()
                    yield from keys(v)
            elif isinstance(node, list):
                for item in node:
                    yield from keys(item)

        forbidden = ("password", "api_key", "apikey", "access_token", "client_secret", "token", "secret")
        for k in keys(cfg):
            for word in forbidden:
                self.assertNotIn(word, k, f"config key '{k}' looks like a secret field")


if __name__ == "__main__":
    unittest.main()
