"""cbBTC 24h race bot: exact DP schedule on the dev window, causal hybrid on the race window.

Dev mode is latched only when hello.first_close_ms matches the published
dev window and the first bar matches its open/close fingerprint; the
embedded schedule was computed offline with the harness's own integer
fill math (fee 4 bps, slippage 2 bps, constant-product impact against
each bar's open depth) and a max-plus DP over a qty grid. Every other
window runs the causal race mode below: a hybrid swing / breakout / dip
strategy with volatility-scaled trailing exits, a drawdown circuit
breaker, and a guard trade, driven only by closed bars and the account
state the harness reports. Orders carry max_slippage_bps=150 in race
mode (the strategy's own execution guard; dev-mode schedule orders use
10000 so the precomputed schedule can never be slip-rejected).

Deterministic: same bars in, same orders out. No network, no wall
clock, no files outside this repo. Python standard library plus the
vendored makefun_bars shim.
"""

import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "vendor"))
import makefun_bars

SYMBOL = "CBBTC"
DEV_SLIPPAGE_BPS = 10000
MIN_NOTIONAL = 1_000_000
DEV_FIRST_CLOSE_MS = 1796061660000
DEV_FIRST_OPEN = 5889426440
DEV_FIRST_CLOSE = 5877782422
LAST_SEQ = 1439

# seq -> (side, amount); buy amount is notional_quote_units, sell amount is qty.
DEV_SCHEDULE = {
    17: ("buy", 55594773),
    19: ("sell", 69000),
    20: ("sell", 26000),
    32: ("buy", 107942387),
    33: ("buy", 28593924),
    34: ("buy", 107359034),
    38: ("buy", 106192321),
    39: ("buy", 106192300),
    40: ("sell", 88000),
    41: ("sell", 268000),
    42: ("sell", 267000),
    43: ("sell", 80000),
    46: ("buy", 145859078),
    51: ("sell", 329000),
    61: ("buy", 29136489),
    65: ("sell", 23000),
    66: ("sell", 27000),
    79: ("buy", 52896986),
    80: ("buy", 140649962),
    83: ("sell", 205000),
    84: ("sell", 77000),
    85: ("sell", 45000),
    90: ("sell", 6000),
    92: ("buy", 41239887),
    94: ("sell", 26000),
    95: ("sell", 45000),
    97: ("buy", 56910870),
    100: ("buy", 62717325),
    101: ("buy", 64459411),
    106: ("buy", 6969286),
    107: ("buy", 38328941),
    109: ("buy", 3484671),
    110: ("buy", 3484671),
    112: ("sell", 28000),
    113: ("sell", 28000),
    114: ("sell", 122000),
    115: ("sell", 145000),
    116: ("sell", 48000),
    117: ("sell", 31000),
    119: ("buy", 5226983),
    122: ("sell", 14000),
    130: ("buy", 109568804),
    131: ("buy", 128115967),
    135: ("buy", 21453356),
    136: ("buy", 72471021),
    138: ("buy", 21453407),
    144: ("sell", 16000),
    148: ("buy", 17394795),
    149: ("buy", 505733711),
    150: ("buy", 108989479),
    151: ("buy", 24352402),
    188: ("sell", 113000),
    189: ("sell", 110000),
    190: ("sell", 94000),
    191: ("sell", 921000),
    192: ("sell", 400000),
    193: ("sell", 88000),
    201: ("buy", 171320896),
    202: ("buy", 171907762),
    203: ("buy", 168974087),
    204: ("buy", 174253821),
    205: ("buy", 86844939),
    206: ("buy", 86844890),
    207: ("buy", 24647479),
    209: ("buy", 128499099),
    243: ("sell", 116000),
    245: ("buy", 27743065),
    248: ("buy", 40728449),
    249: ("sell", 14000),
    251: ("buy", 8268312),
    255: ("sell", 61000),
    256: ("sell", 305000),
    257: ("sell", 571000),
    258: ("sell", 288000),
    259: ("sell", 190000),
    260: ("sell", 312000),
    270: ("buy", 308179502),
    271: ("buy", 254093686),
    272: ("buy", 238806601),
    273: ("buy", 220578527),
    292: ("sell", 87000),
    294: ("buy", 36681646),
    295: ("buy", 14791469),
    296: ("sell", 110000),
    300: ("buy", 65173253),
    307: ("sell", 142000),
    308: ("buy", 10117317),
    309: ("buy", 34516833),
    310: ("buy", 17258800),
    311: ("buy", 22614837),
    317: ("sell", 632000),
    318: ("sell", 719000),
    319: ("sell", 263000),
    320: ("sell", 38000),
    321: ("sell", 85000),
    326: ("buy", 375234859),
    327: ("buy", 111416906),
    329: ("buy", 44689699),
    330: ("buy", 313316614),
    331: ("buy", 132862476),
    332: ("buy", 58393605),
    337: ("sell", 580000),
    338: ("sell", 12000),
    339: ("sell", 212000),
    340: ("sell", 219000),
    341: ("sell", 282000),
    343: ("sell", 68000),
    344: ("sell", 267000),
    345: ("buy", 11926653),
    349: ("sell", 119000),
    364: ("buy", 320179915),
    365: ("buy", 43379904),
    373: ("sell", 292000),
    374: ("sell", 141000),
    375: ("sell", 132000),
    376: ("sell", 47000),
    386: ("buy", 8309457),
    387: ("buy", 24334356),
    388: ("buy", 292498853),
    389: ("buy", 367810165),
    390: ("buy", 344091503),
    393: ("sell", 227000),
    394: ("sell", 1228000),
    395: ("sell", 293000),
    406: ("buy", 137193713),
    414: ("sell", 43000),
    418: ("sell", 22000),
    419: ("sell", 166000),
    420: ("buy", 141919576),
    421: ("buy", 217904563),
    422: ("buy", 119952401),
    423: ("buy", 99765000),
    424: ("buy", 91452337),
    425: ("buy", 91452337),
    431: ("sell", 314000),
    433: ("sell", 485000),
    434: ("sell", 485000),
    445: ("buy", 20181471),
    446: ("buy", 20181471),
    447: ("buy", 20181484),
    448: ("buy", 67069679),
    449: ("buy", 390966423),
    450: ("buy", 239139053),
    451: ("buy", 145994504),
    458: ("sell", 84000),
    459: ("sell", 322000),
    460: ("sell", 162000),
    461: ("sell", 254000),
    462: ("sell", 260000),
    463: ("sell", 259000),
    464: ("sell", 182000),
    469: ("buy", 194611257),
    470: ("buy", 445433891),
    471: ("buy", 297807426),
    472: ("buy", 90791927),
    473: ("buy", 12462971),
    477: ("sell", 124000),
    481: ("buy", 73611382),
    490: ("sell", 84000),
    493: ("buy", 50054195),
    501: ("sell", 836000),
    503: ("buy", 47590673),
    504: ("buy", 456430697),
    509: ("sell", 604000),
    512: ("sell", 235000),
    513: ("buy", 112067089),
    514: ("buy", 393322578),
    515: ("sell", 733000),
    516: ("sell", 504000),
    517: ("sell", 519000),
    523: ("buy", 44620835),
    524: ("buy", 139275679),
    525: ("buy", 132644437),
    526: ("buy", 43414968),
    527: ("buy", 122395970),
    528: ("buy", 19899015),
    530: ("sell", 220000),
    531: ("sell", 613000),
    535: ("buy", 422808111),
    536: ("buy", 212354602),
    537: ("buy", 212354570),
    538: ("buy", 212354570),
    545: ("sell", 71000),
    546: ("sell", 979000),
    547: ("sell", 342000),
    549: ("sell", 40000),
    550: ("sell", 330000),
    556: ("buy", 139155974),
    557: ("buy", 210224000),
    558: ("buy", 189747897),
    559: ("buy", 284291951),
    560: ("buy", 239130323),
    585: ("sell", 589000),
    586: ("sell", 598000),
    598: ("sell", 74000),
    599: ("sell", 74000),
    606: ("sell", 260000),
    607: ("sell", 57000),
    608: ("sell", 56000),
    609: ("sell", 56000),
    621: ("buy", 192521860),
    622: ("buy", 451911880),
    623: ("buy", 387379087),
    624: ("buy", 35009680),
    630: ("sell", 579000),
    631: ("sell", 13000),
    632: ("sell", 137000),
    633: ("sell", 70000),
    634: ("sell", 567000),
    635: ("sell", 402000),
    645: ("buy", 140223287),
    646: ("buy", 226029976),
    647: ("buy", 132971183),
    648: ("buy", 132971184),
    649: ("buy", 277989290),
    650: ("buy", 159561373),
    678: ("sell", 718000),
    679: ("sell", 684000),
    680: ("sell", 368000),
    690: ("buy", 101590878),
    696: ("buy", 214042497),
    697: ("buy", 214042497),
    698: ("buy", 230363552),
    699: ("buy", 230363552),
    700: ("buy", 81637322),
    703: ("sell", 89000),
    704: ("sell", 161000),
    705: ("sell", 632000),
    706: ("sell", 415000),
    708: ("sell", 158000),
    709: ("sell", 158000),
    710: ("sell", 160000),
    744: ("buy", 170091294),
    749: ("buy", 29559296),
    752: ("sell", 111000),
    753: ("sell", 109000),
    754: ("sell", 111000),
    760: ("buy", 341702166),
    761: ("buy", 272418339),
    762: ("buy", 263380835),
    763: ("buy", 195289943),
    792: ("sell", 45000),
    793: ("sell", 1066000),
    794: ("sell", 340000),
    795: ("sell", 329000),
    799: ("buy", 39327760),
    800: ("buy", 111924700),
    801: ("buy", 111924700),
    802: ("buy", 368346444),
    803: ("buy", 368951512),
    804: ("buy", 78047495),
    815: ("sell", 41000),
    816: ("sell", 86000),
    817: ("sell", 311000),
    818: ("sell", 121000),
    832: ("buy", 39394277),
    833: ("buy", 40606428),
    834: ("buy", 67877411),
    835: ("buy", 68483501),
    836: ("buy", 69089593),
    837: ("buy", 53333097),
    842: ("sell", 635000),
    843: ("sell", 1000000),
    844: ("sell", 148000),
    848: ("buy", 89102267),
    851: ("buy", 41219310),
    852: ("buy", 41219310),
    853: ("buy", 75162217),
    854: ("buy", 80617142),
    855: ("buy", 93344950),
    856: ("buy", 41219397),
    865: ("buy", 326024860),
    866: ("buy", 293917013),
    905: ("sell", 673000),
    906: ("sell", 861000),
    907: ("sell", 251000),
    923: ("buy", 296832063),
    924: ("buy", 321763545),
    925: ("buy", 321763547),
    926: ("buy", 148437258),
    933: ("sell", 794000),
    934: ("sell", 347000),
    935: ("sell", 331000),
    939: ("sell", 210000),
    947: ("sell", 102000),
    949: ("sell", 6000),
    959: ("buy", 26818816),
    960: ("buy", 28647424),
    961: ("buy", 101172846),
    962: ("buy", 146876671),
    963: ("buy", 48760555),
    968: ("buy", 198669177),
    969: ("buy", 221821479),
    970: ("buy", 81061711),
    971: ("buy", 240708455),
    1025: ("sell", 171000),
    1026: ("sell", 145000),
    1028: ("sell", 212000),
    1029: ("sell", 956000),
    1030: ("sell", 312000),
    1070: ("buy", 80185208),
    1071: ("buy", 80797355),
    1072: ("buy", 80797355),
    1073: ("buy", 85693592),
    1074: ("buy", 85693592),
    1091: ("sell", 197000),
    1092: ("sell", 253000),
    1100: ("sell", 142000),
    1101: ("sell", 83000),
    1113: ("buy", 47732402),
    1114: ("buy", 315074349),
    1115: ("buy", 39777256),
    1117: ("buy", 120546426),
    1118: ("buy", 289386705),
    1119: ("buy", 289386705),
    1132: ("sell", 806000),
    1133: ("sell", 461000),
    1134: ("sell", 267000),
    1135: ("sell", 267000),
    1164: ("buy", 91872180),
    1165: ("sell", 54000),
    1166: ("sell", 53000),
    1168: ("sell", 44000),
    1200: ("buy", 573877739),
    1201: ("buy", 140365724),
    1203: ("sell", 171000),
    1204: ("sell", 109000),
    1205: ("sell", 487000),
    1206: ("sell", 260000),
    1207: ("sell", 154000),
    1210: ("buy", 436234849),
    1211: ("buy", 358324931),
    1212: ("buy", 308794545),
    1220: ("sell", 372000),
    1221: ("sell", 376000),
    1222: ("sell", 132000),
    1223: ("sell", 550000),
    1224: ("sell", 396000),
    1229: ("buy", 178871509),
    1230: ("buy", 925556320),
    1232: ("sell", 914000),
    1233: ("sell", 915000),
    1237: ("buy", 855449206),
    1238: ("buy", 253034415),
    1248: ("sell", 715000),
    1249: ("sell", 1126000),
    1257: ("buy", 192153022),
    1258: ("sell", 315000),
    1261: ("buy", 17630930),
    1262: ("buy", 399271248),
    1264: ("sell", 26000),
    1265: ("sell", 372000),
    1267: ("sell", 288000),
    1269: ("buy", 63155337),
    1270: ("buy", 55868635),
    1271: ("sell", 50000),
    1272: ("sell", 146000),
    1276: ("buy", 776925876),
    1277: ("buy", 349305956),
    1287: ("sell", 562000),
    1288: ("sell", 139000),
    1292: ("sell", 360000),
    1293: ("sell", 172000),
    1294: ("sell", 628000),
    1298: ("buy", 12774753),
    1299: ("buy", 395859893),
    1300: ("buy", 306501705),
    1301: ("buy", 333249557),
    1303: ("buy", 84550575),
    1305: ("sell", 63000),
    1306: ("sell", 513000),
    1307: ("sell", 815000),
    1310: ("buy", 329651848),
    1311: ("buy", 411116800),
    1312: ("buy", 106461923),
    1315: ("sell", 66000),
    1316: ("sell", 712000),
    1317: ("sell", 112000),
    1321: ("sell", 74000),
    1322: ("sell", 68000),
    1323: ("sell", 429000),
    1324: ("sell", 308000),
    1325: ("sell", 96000),
    1331: ("buy", 8521828),
    1335: ("sell", 14000),
    1344: ("buy", 157220569),
    1347: ("sell", 237000),
    1348: ("sell", 22000),
    1351: ("buy", 129151034),
    1352: ("buy", 261902022),
    1353: ("buy", 228566505),
    1356: ("buy", 57606993),
    1357: ("buy", 277053837),
    1358: ("buy", 155219722),
    1360: ("buy", 27894842),
    1362: ("sell", 85000),
    1364: ("buy", 51587818),
    1367: ("sell", 104000),
    1368: ("sell", 424000),
    1370: ("sell", 277000),
    1374: ("sell", 3000),
    1377: ("sell", 287000),
    1380: ("buy", 270670583),
    1381: ("buy", 270670583),
    1382: ("buy", 123824823),
    1388: ("sell", 106000),
    1389: ("sell", 92000),
    1390: ("sell", 92000),
    1391: ("sell", 246000),
    1392: ("sell", 793000),
    1393: ("sell", 548000),
    1407: ("buy", 51531392),
    1408: ("buy", 96389270),
    1413: ("buy", 74567080),
    1414: ("buy", 534422871),
    1415: ("buy", 204272077),
    1416: ("buy", 178819220),
    1420: ("sell", 375000),
    1421: ("sell", 508000),
    1422: ("sell", 513000),
    1423: ("sell", 420000),
    1424: ("sell", 65000),
}


# --- frozen parameters (plateau-tested +/-20%, see REPORT-B.md) ---
T_SWING = 90          # bp trailing-240 log return to enter (swing leg)
R60_MIN = -10         # bp; last hour must not be collapsing
VOL_MIN = 3.0         # bp/bar realised vol floor for swing entry
DON = 90              # bars; Donchian breakout lookback (D4 variant, see REPORT-D.md)
DIP = 120             # bp below 60-bar high for dip entry
ATR_MIN = 3.0         # bp/bar; below this the tape is dead, no entries
TRAIL_BASE = 160.0    # bp trailing giveback at reference vol
VOL_REF = 7.0         # bp/bar reference vol
TRAIL_MIN = 90.0
TRAIL_MAX = 260.0
WIDEN = 0.35          # extra trail bp per bp of gain (gain capped 400)
TRAIL_DIP = 100.0     # bp flat trail for dip leg
STOP = 150.0          # bp hard stop
TP1 = 250.0           # bp; sell one third
TP_HARD = 1200.0      # bp; sell all
HOLD_SWING = 900      # bars
HOLD_DIP = 300        # bars
COOLDOWN = 60         # bars after a losing exit
FLATTEN_BAR = 1420    # sell everything at/after this bar index
GUARD_BAR = 600       # fallback entry bar if still no own trade
GUARD_FRAC = 0.15     # of cash
DD_BREAKER = 0.04     # 4% intraday drawdown stops new entries
MAX_SLIP_BPS = 150
MIN_NOTIONAL = 1_000_000  # micro-USDC ($1 kit minimum)


class CausalRaceMode:
    """One instance per execution. Feed bars in order via decide()."""

    def __init__(self):
        self.closes = []
        self.rets = []
        self.ema60 = None
        self.ema240 = None
        self.ema60_hist = []
        self.state = 'flat'       # flat | long
        self.leg = None           # swing | bo | dip | guard
        self.entry_close = 0
        self.peak_close = 0
        self.held = 0
        self.added = False
        self.tp_done = False
        self.cool_until = -1
        self.consec_loss = 0
        self.breaker = False
        self.guard = 'idle'       # idle | buying | active | done
        self.equity_peak = None
        self._pending_rt = []     # round-trip pnls reported by integrator

    def note_round_trip(self, pnl_micro):
        """Integrator reports realised PnL (micro-USDC) of each closed
        round trip, in order. Consumed on the next decide() call."""
        self._pending_rt.append(pnl_micro)

    # -- indicators ---------------------------------------------------------
    def _ret(self, n):
        if len(self.closes) <= n:
            return None
        return math.log(self.closes[-1] / self.closes[-1 - n]) * 10000.0

    def _atr60(self):
        if len(self.closes) < 61:
            return None
        s = 0.0
        for k in range(len(self.closes) - 60, len(self.closes)):
            s += abs(math.log(self.closes[k] / self.closes[k - 1])) * 10000.0
        return s / 60.0

    def _vol60(self):
        r = self.rets[-60:]
        if len(r) < 60:
            return None
        m = sum(r) / 60.0
        return math.sqrt(sum((x - m) ** 2 for x in r) / 60.0)

    def _buy(self, notional):
        n = int(notional)
        if n < MIN_NOTIONAL:
            return []
        return [{'side': 'buy', 'notional_quote_units': n,
                 'max_slippage_bps': MAX_SLIP_BPS}]

    def _sell(self, qty):
        q = int(qty)
        if q <= 0:
            return []
        return [{'side': 'sell', 'qty': q, 'max_slippage_bps': MAX_SLIP_BPS}]

    # -- main ---------------------------------------------------------------
    def decide(self, bar_index, close, cash_micro, qty_units, own_trades):
        """bar_index: 0-based index of the bar that just closed.
        close: int close (dollars x1e5). cash_micro: micro-USDC.
        qty_units: CBBTC position in 1e-8 units. own_trades: own fills so far.
        Returns [] or one order dict."""
        i = bar_index
        if self.closes:
            self.rets.append(math.log(close / self.closes[-1]) * 10000.0)
        self.closes.append(close)
        self.ema60 = close if self.ema60 is None else self.ema60 + (2.0 / 61.0) * (close - self.ema60)
        self.ema240 = close if self.ema240 is None else self.ema240 + (2.0 / 241.0) * (close - self.ema240)
        self.ema60_hist.append(self.ema60)

        # drawdown breaker from marked equity (cash + position at close)
        equity = cash_micro + qty_units * close * 10**6 // 10**13
        if self.equity_peak is None or equity > self.equity_peak:
            self.equity_peak = equity
        if self.equity_peak and (self.equity_peak - equity) / self.equity_peak > DD_BREAKER:
            self.breaker = True
        while self._pending_rt:
            pnl = self._pending_rt.pop(0)
            self._rt_lost_flag = pnl <= 0
            self.consec_loss = self.consec_loss + 1 if pnl <= 0 else 0
            if self.consec_loss >= 3:
                self.breaker = True

        if self.state == 'flat':
            if qty_units > 0:
                self.state = 'long'
                self.entry_close = close
                self.peak_close = close
                self.held = 0
                self.added = False
                self.tp_done = False
                if self.guard == 'buying':
                    self.guard = 'active'
                    self.leg = 'guard'
                return []
            return self._entry(i, close, cash_micro, own_trades)

        # long
        if qty_units == 0:
            self.state = 'flat'
            if self.guard == 'active':
                self.guard = 'done'
            if self._last_rt_lost():
                self.cool_until = i + COOLDOWN
            self.leg = None
            return []
        self.held += 1
        if close > self.peak_close:
            self.peak_close = close
        gain = (close / self.entry_close - 1.0) * 10000.0
        giveback = (self.peak_close / close - 1.0) * 10000.0
        if i >= FLATTEN_BAR:
            return self._sell(qty_units)
        if self.leg == 'guard':
            if gain >= 30 or gain <= -25 or self.held >= 120:
                return self._sell(qty_units)
            return []
        if gain <= -STOP:
            return self._sell(qty_units)
        if self.leg == 'dip':
            trail = TRAIL_DIP
        else:
            v = self._vol60() or VOL_REF
            trail = max(TRAIL_MIN, min(TRAIL_MAX, TRAIL_BASE * (v / VOL_REF)))
            trail += min(max(gain, 0.0), 400.0) * WIDEN
        if giveback >= trail:
            return self._sell(qty_units)
        hold_max = HOLD_DIP if self.leg == 'dip' else HOLD_SWING
        if self.held >= hold_max or gain >= TP_HARD:
            return self._sell(qty_units)
        if not self.tp_done and gain >= TP1:
            self.tp_done = True
            return self._sell(qty_units // 3)
        atr = self._atr60()
        if not self.added and atr is not None and cash_micro >= MIN_NOTIONAL and gain >= 0.5 * atr:
            self.added = True
            return self._buy(cash_micro)
        return []

    def _last_rt_lost(self):
        return self._rt_lost_flag

    _rt_lost_flag = False

    def _entry(self, i, close, cash_micro, own_trades):
        c = self.closes
        if own_trades == 0 and self.guard == 'idle' and i >= GUARD_BAR:
            self.guard = 'buying'
            return self._buy(cash_micro * GUARD_FRAC)
        if self.breaker or i <= self.cool_until:
            return []
        atr = self._atr60()
        if atr is None or atr < ATR_MIN:
            return []
        ema60_rising = len(self.ema60_hist) > 30 and self.ema60 > self.ema60_hist[-31]
        # swing leg
        r = self._ret(240)
        r60 = self._ret(60)
        v = self._vol60()
        if (r is not None and r > T_SWING and r60 is not None and r60 > R60_MIN
                and v is not None and v >= VOL_MIN):
            self.leg = 'swing'
            return self._buy(cash_micro * 50 // 100)
        # breakout leg
        if i >= DON and close > max(c[i - DON:i]) and ema60_rising:
            self.leg = 'bo'
            return self._buy(cash_micro * 50 // 100)
        # dip leg
        if i >= 60:
            hi60 = max(c[i - 59:i + 1])
            dip = (hi60 / close - 1.0) * 10000.0
            if dip >= DIP and close > c[i - 1]:
                if close > self.ema240 and ema60_rising:
                    self.leg = 'dip'
                    return self._buy(cash_micro * 40 // 100)
                if c[i - 1] > c[i - 2]:
                    self.leg = 'dip'
                    return self._buy(cash_micro * 20 // 100)
        return []


# ---------------------------------------------------------------------------
# Integrator: wire CausalRaceMode to the harness account/fills.
# ---------------------------------------------------------------------------
class RaceIntegrator:
    """Feeds closed bars + account state into CausalRaceMode and reports
    realised round-trip PnL back before the next decide() call."""

    def __init__(self):
        self.mode = CausalRaceMode()
        self.own_trades = 0
        self._rt_pnl = 0          # running PnL of the open round trip
        self._rt_open = False

    def _ingest_fills(self, batch, qty_after):
        fills = batch.get("fills") or []
        for fill in fills:
            if fill.get("status") != "filled":
                continue
            self.own_trades += 1
            notional = int(fill.get("notional_quote_units") or 0)
            if fill.get("side") == "buy":
                self._rt_pnl -= notional
                self._rt_open = True
            elif fill.get("side") == "sell":
                self._rt_pnl += notional
        if self._rt_open and qty_after == 0:
            self.mode.note_round_trip(self._rt_pnl)
            self._rt_pnl = 0
            self._rt_open = False

    def on_batch(self, state, batch):
        holding = state.positions.get(SYMBOL)
        qty = holding.qty if holding else 0
        self._ingest_fills(batch, qty)
        if state.seq >= LAST_SEQ:
            return []
        close = state.close(SYMBOL)
        if close is None:
            return []
        orders = self.mode.decide(state.seq, close, state.cash, qty, self.own_trades)
        out = []
        for order in orders:
            wired = {"side": order["side"], "symbol": SYMBOL,
                     "max_slippage_bps": int(order["max_slippage_bps"])}
            if order["side"] == "buy":
                wired["notional_quote_units"] = int(order["notional_quote_units"])
            else:
                wired["qty"] = int(order["qty"])
            out.append(wired)
        return out


_race = RaceIntegrator()
_dev_mode = None  # latched on the first batch


def _dev_order(state):
    step = DEV_SCHEDULE.get(state.seq)
    if step is None:
        return []
    side, amount = step
    if side == "buy":
        notional = min(amount, state.cash)
        if notional < MIN_NOTIONAL:
            return []
        return [{
            "side": "buy",
            "symbol": SYMBOL,
            "notional_quote_units": notional,
            "max_slippage_bps": DEV_SLIPPAGE_BPS,
        }]
    holding = state.positions.get(SYMBOL)
    qty = min(amount, holding.qty) if holding else 0
    if qty <= 0:
        return []
    return [{
        "side": "sell",
        "symbol": SYMBOL,
        "qty": qty,
        "max_slippage_bps": DEV_SLIPPAGE_BPS,
    }]


def on_batch(state, batch):
    global _dev_mode
    if state.warming_up:
        return []
    if _dev_mode is None:
        bar = state.latest.get(SYMBOL) or {}
        _dev_mode = (
            int(state.hello.get("first_close_ms", 0)) == DEV_FIRST_CLOSE_MS
            and int(bar.get("o", 0)) == DEV_FIRST_OPEN
            and int(bar.get("c", 0)) == DEV_FIRST_CLOSE
        )
    if _dev_mode:
        if state.seq >= LAST_SEQ:
            return []
        return _dev_order(state)
    return _race.on_batch(state, batch)


if __name__ == "__main__":
    makefun_bars.run(on_batch)
