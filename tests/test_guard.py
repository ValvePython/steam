import json
import unittest
import mock

from steam import guard as g


def _authenticator_with_session(session):
    backend = mock.Mock()
    backend.logged_on = True
    backend.steam_id = 123
    backend.get_web_session.return_value = session
    return g.SteamAuthenticator(backend=backend)


def _session_returning(payload=None, json_error=False):
    session = mock.Mock()
    session.cookies.get.return_value = 'sessionid'
    if json_error:
        session.post.return_value.json.side_effect = json.JSONDecodeError(
            'Expecting value', '<html>error</html>', 0)
    else:
        session.post.return_value.json.return_value = payload
    return session

class TCguard(unittest.TestCase):
    def test_generate_twofactor_code_for_time(self):
        code = g.generate_twofactor_code_for_time(b'superdupersecret', timestamp=3000030)
        self.assertEqual(code, 'YRGQJ')

        code = g.generate_twofactor_code_for_time(b'superdupersecret', timestamp=3000029)
        self.assertEqual(code, '94R9D')

    def test_generate_confirmation_key(self):
        key = g.generate_confirmation_key(b'itsmemario', '', 100000)
        self.assertEqual(key, b'\xed\xb5\xe5\xad\x8f\xf1\x99\x01\xc8-w\xd6\xb5 p\xccz\xd7\xd1\x05')

        key = g.generate_confirmation_key(b'itsmemario', 'allow', 100000)
        self.assertEqual(key, b"Q'\x06\x80\xe1g\xa8m$\xb2hV\xe6g\x8b'\x8f\xf1L\xb0")

    def test_has_phone_number_non_json_response(self):
        # Steam returning an HTML error page makes .json() raise
        # JSONDecodeError; that must be reported, not propagated.
        sa = _authenticator_with_session(_session_returning(json_error=True))
        self.assertEqual(sa.has_phone_number(),
                         {'success': False, 'has_phone': False})

    def test_add_refuses_when_phone_check_fails(self):
        sa = _authenticator_with_session(_session_returning(json_error=True))
        sa._send_request = mock.Mock()
        with self.assertRaises(g.SteamAuthenticatorError):
            sa.add()
        sa._send_request.assert_not_called()

    def test_add_refuses_when_account_has_no_phone(self):
        sa = _authenticator_with_session(_session_returning(
            {'success': True, 'has_phone': False}))
        sa._send_request = mock.Mock()
        with self.assertRaises(g.SteamAuthenticatorError):
            sa.add()
        sa._send_request.assert_not_called()
