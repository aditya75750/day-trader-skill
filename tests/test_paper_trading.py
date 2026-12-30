import unittest

from market_data.paper_trading import PaperBroker


class PaperBrokerTests(unittest.TestCase):
    def test_buy_and_sell_records_net_pnl_and_fees(self):
        broker = PaperBroker(1000, fee_rate=0.01)
        broker.buy(2, 100, "t1")
        result = broker.sell(2, 110, "t2")
        self.assertAlmostEqual(result["gross_pnl"], 20)
        self.assertAlmostEqual(result["net_pnl"], 15.8)
        self.assertAlmostEqual(broker.cash, 1015.8)
        self.assertEqual(broker.snapshot()["position_quantity"], 0)

    def test_rejects_insufficient_cash(self):
        broker = PaperBroker(100, fee_rate=0)
        with self.assertRaises(ValueError):
            broker.buy(2, 100)

    def test_rejects_second_buy_while_position_open(self):
        broker = PaperBroker(1000, fee_rate=0)
        broker.buy(1, 100)
        with self.assertRaises(ValueError):
            broker.buy(1, 100)

    def test_rejects_partial_close_in_first_version(self):
        broker = PaperBroker(1000, fee_rate=0)
        broker.buy(2, 100)
        with self.assertRaises(ValueError):
            broker.sell(1, 110)

    def test_snapshot_marks_unrealized_pnl(self):
        broker = PaperBroker(1000, fee_rate=0)
        broker.buy(2, 100)
        snapshot = broker.snapshot(105)
        self.assertAlmostEqual(snapshot["unrealized_gross_pnl"], 10)
        self.assertEqual(snapshot["mode"], "paper_only_no_live_connection")

    def test_second_round_trip_charges_current_entry_and_exit_fees(self):
        broker = PaperBroker(1000, fee_rate=0.01)
        broker.buy(1, 100)
        broker.sell(1, 110)
        broker.buy(1, 200)
        result = broker.sell(1, 210)
        self.assertAlmostEqual(result["net_pnl"], 5.9)


if __name__ == "__main__":
    unittest.main()
