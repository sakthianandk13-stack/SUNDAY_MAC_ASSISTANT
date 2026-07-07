import unittest
from unittest.mock import patch
from router import normalize_tanglish, route_command

class TestRouting(unittest.TestCase):
    def test_normalize_tanglish_verbs(self):
        self.assertEqual(normalize_tanglish("screenshot edu"), "take screenshot")
        self.assertEqual(normalize_tanglish("screenshot eduthuko"), "take screenshot")
        self.assertEqual(normalize_tanglish("peru sollu"), "tell peru")

    def test_normalize_markers(self):
        self.assertEqual(normalize_tanglish("screenshot ah edu"), "take screenshot")
        self.assertEqual(normalize_tanglish("bin la podu"), "move to bin")

    @patch('router.volume_up')
    @patch('router.volume_down')
    @patch('router.take_screenshot')
    @patch('router.send_whatsapp_message')
    @patch('router.search_tradingview')
    def test_route_commands(self, mock_tradingview, mock_whatsapp, mock_screenshot, mock_vol_down, mock_vol_up):
        mock_vol_up.return_value = "mock_volume_up"
        mock_vol_down.return_value = "mock_volume_down"
        mock_screenshot.return_value = "mock_screenshot"
        mock_whatsapp.return_value = "mock_whatsapp"
        mock_tradingview.return_value = "mock_tradingview"
        
        self.assertEqual(route_command("volume up"), "mock_volume_up")
        self.assertEqual(route_command("volume down"), "mock_volume_down")
        self.assertEqual(route_command("screenshot take"), "mock_screenshot")

        # Test WhatsApp routing variations
        route_command("send hi to aravind on whatsapp")
        mock_whatsapp.assert_called_with("aravind", "hi")

        route_command("whatsapp message hello there to john doe")
        mock_whatsapp.assert_called_with("john doe", "hello there")

        # Test TradingView routing variations
        route_command("open tradingview and search AAPL")
        mock_tradingview.assert_called_with("aapl")

        route_command("show BTCUSD on tradingview")
        mock_tradingview.assert_called_with("btcusd")

    def test_negations_bypassed(self):
        # Negations should bypass routing and return None (fall back to conversational LLM)
        self.assertIsNone(route_command("open panna mudiyala professor"))
        self.assertIsNone(route_command("screenshot edu panna mudila"))
        self.assertIsNone(route_command("volume down panna mudiyathu"))
        self.assertIsNone(route_command("analyze panna mudila"))

if __name__ == "__main__":
    unittest.main()
