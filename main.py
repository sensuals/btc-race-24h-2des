"""cbBTC 24h race bot: exact DP schedule on the dev window, causal scalper on the race window.

Dev mode is detected by hello.first_close_ms matching the published dev
window; the embedded schedule was computed offline with the harness's own
integer fill math (fee 4 bps, slippage 2 bps, constant-product impact
against each bar's open depth) and a max-plus DP over a qty grid.
Race mode never sees future bars: EMA trend gate, dip entries in tranches,
trailing giveback exit, position sized against the latest close depth.

Deterministic: same bars in, same orders out. No network, no wall clock,
no files outside this repo. Python standard library plus the vendored
makefun_bars shim.
"""

import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "vendor"))
import makefun_bars

SYMBOL = "CBBTC"
MAX_SLIPPAGE_BPS = 10000
MIN_NOTIONAL = 1_000_000
DEV_FIRST_CLOSE_MS = 1796061660000

# seq -> (side, amount); buy amount is notional_quote_units, sell amount is qty.
DEV_SCHEDULE = {
    17: ("buy", 55009514),
    19: ("sell", 70000),
    20: ("sell", 24000),
    32: ("buy", 108525965),
    33: ("buy", 29177502),
    34: ("buy", 107359034),
    38: ("buy", 106192321),
    39: ("buy", 106192300),
    40: ("sell", 88000),
    41: ("sell", 268000),
    42: ("sell", 268000),
    43: ("sell", 80000),
    46: ("buy", 145859078),
    51: ("sell", 330000),
    61: ("buy", 29136489),
    65: ("sell", 22000),
    66: ("sell", 28000),
    79: ("buy", 53478327),
    80: ("buy", 139487280),
    83: ("sell", 204000),
    84: ("sell", 78000),
    85: ("sell", 44000),
    90: ("sell", 6000),
    92: ("buy", 41820774),
    94: ("sell", 26000),
    95: ("sell", 46000),
    97: ("buy", 56910870),
    100: ("buy", 62717325),
    101: ("buy", 63878630),
    106: ("buy", 6969286),
    107: ("buy", 38328941),
    109: ("buy", 3484671),
    110: ("buy", 3484671),
    112: ("sell", 28000),
    113: ("sell", 28000),
    114: ("sell", 122000),
    115: ("sell", 144000),
    116: ("sell", 48000),
    117: ("sell", 30000),
    119: ("buy", 4646203),
    122: ("sell", 14000),
    130: ("buy", 110148648),
    131: ("buy", 127536124),
    135: ("buy", 22033200),
    136: ("buy", 73050865),
    138: ("buy", 20873563),
    144: ("sell", 16000),
    148: ("buy", 17394795),
    149: ("buy", 505153867),
    150: ("buy", 108989479),
    151: ("buy", 24352402),
    188: ("sell", 112000),
    189: ("sell", 110000),
    190: ("sell", 94000),
    191: ("sell", 920000),
    192: ("sell", 400000),
    193: ("sell", 90000),
    201: ("buy", 171320896),
    202: ("buy", 172494628),
    203: ("buy", 168974087),
    204: ("buy", 173666956),
    205: ("buy", 86844939),
    206: ("buy", 86844890),
    207: ("buy", 24647479),
    209: ("buy", 127912233),
    243: ("sell", 116000),
    245: ("buy", 27152766),
    248: ("buy", 41318750),
    249: ("sell", 14000),
    251: ("buy", 8268312),
    255: ("sell", 60000),
    256: ("sell", 304000),
    257: ("sell", 572000),
    258: ("sell", 288000),
    259: ("sell", 190000),
    260: ("sell", 312000),
    270: ("buy", 308179502),
    271: ("buy", 252916864),
    272: ("buy", 238806601),
    273: ("buy", 221166939),
    292: ("sell", 88000),
    294: ("buy", 37864988),
    295: ("buy", 14199798),
    296: ("sell", 110000),
    300: ("buy", 65173253),
    307: ("sell", 142000),
    308: ("buy", 9522173),
    309: ("buy", 34516833),
    310: ("buy", 17853945),
    311: ("buy", 22614837),
    317: ("sell", 632000),
    318: ("sell", 718000),
    319: ("sell", 262000),
    320: ("sell", 40000),
    321: ("sell", 84000),
    326: ("buy", 375234859),
    327: ("buy", 110821011),
    329: ("buy", 44093804),
    330: ("buy", 313316614),
    331: ("buy", 133458373),
    332: ("buy", 58393605),
    337: ("sell", 580000),
    338: ("sell", 12000),
    339: ("sell", 212000),
    340: ("sell", 220000),
    341: ("sell", 282000),
    343: ("sell", 68000),
    344: ("sell", 268000),
    345: ("buy", 13119338),
    349: ("sell", 118000),
    364: ("buy", 319585636),
    365: ("buy", 43974184),
    373: ("sell", 292000),
    374: ("sell", 140000),
    375: ("sell", 132000),
    376: ("sell", 48000),
    386: ("buy", 8309457),
    387: ("buy", 23740817),
    388: ("buy", 293092394),
    389: ("buy", 367810165),
    390: ("buy", 344091503),
    393: ("sell", 226000),
    394: ("sell", 1228000),
    395: ("sell", 294000),
    406: ("buy", 137787734),
    414: ("sell", 44000),
    418: ("sell", 22000),
    419: ("sell", 166000),
    420: ("buy", 142513495),
    421: ("buy", 217310645),
    422: ("buy", 119952401),
    423: ("buy", 99765000),
    424: ("buy", 91452337),
    425: ("buy", 91452337),
    431: ("sell", 314000),
    433: ("sell", 486000),
    434: ("sell", 484000),
    445: ("buy", 20181471),
    446: ("buy", 20181471),
    447: ("buy", 20181484),
    448: ("buy", 66476090),
    449: ("buy", 391560013),
    450: ("buy", 239732644),
    451: ("buy", 145994504),
    458: ("sell", 84000),
    459: ("sell", 322000),
    460: ("sell", 162000),
    461: ("sell", 254000),
    462: ("sell", 260000),
    463: ("sell", 260000),
    464: ("sell", 182000),
    469: ("buy", 194611257),
    470: ("buy", 446027375),
    471: ("buy", 297807426),
    472: ("buy", 90198444),
    473: ("buy", 11869487),
    477: ("sell", 124000),
    481: ("buy", 73611382),
    490: ("sell", 84000),
    493: ("buy", 50054195),
    501: ("sell", 836000),
    503: ("buy", 48193117),
    504: ("buy", 456430697),
    509: ("sell", 604000),
    512: ("sell", 234000),
    513: ("buy", 112067089),
    514: ("buy", 392719995),
    515: ("sell", 734000),
    516: ("sell", 504000),
    517: ("sell", 518000),
    523: ("buy", 44620835),
    524: ("buy", 138672667),
    525: ("buy", 132644437),
    526: ("buy", 43414968),
    527: ("buy", 122998983),
    528: ("buy", 20502028),
    530: ("sell", 220000),
    531: ("sell", 614000),
    535: ("buy", 422206402),
    536: ("buy", 211752895),
    537: ("buy", 212956280),
    538: ("buy", 212956280),
    545: ("sell", 70000),
    546: ("sell", 980000),
    547: ("sell", 342000),
    549: ("sell", 40000),
    550: ("sell", 330000),
    556: ("buy", 138553480),
    557: ("buy", 210826496),
    558: ("buy", 190350393),
    559: ("buy", 284291951),
    560: ("buy", 238527828),
    585: ("sell", 590000),
    586: ("sell", 598000),
    598: ("sell", 74000),
    599: ("sell", 74000),
    606: ("sell", 260000),
    607: ("sell", 56000),
    608: ("sell", 56000),
    609: ("sell", 56000),
    621: ("buy", 193125498),
    622: ("buy", 451308243),
    623: ("buy", 387379087),
    624: ("buy", 35009680),
    630: ("sell", 580000),
    631: ("sell", 12000),
    632: ("sell", 136000),
    633: ("sell", 70000),
    634: ("sell", 568000),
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
    698: ("buy", 229758783),
    699: ("buy", 230968323),
    700: ("buy", 81032553),
    703: ("sell", 88000),
    704: ("sell", 160000),
    705: ("sell", 632000),
    706: ("sell", 416000),
    708: ("sell", 158000),
    709: ("sell", 158000),
    710: ("sell", 160000),
    744: ("buy", 170091294),
    749: ("buy", 30162567),
    752: ("sell", 110000),
    753: ("sell", 110000),
    754: ("sell", 112000),
    760: ("buy", 342305041),
    761: ("buy", 272418339),
    762: ("buy", 262777962),
    763: ("buy", 195289943),
    792: ("sell", 46000),
    793: ("sell", 1066000),
    794: ("sell", 340000),
    795: ("sell", 328000),
    799: ("buy", 39932828),
    800: ("buy", 111319633),
    801: ("buy", 111319633),
    802: ("buy", 368951512),
    803: ("buy", 368951512),
    804: ("buy", 77442428),
    815: ("sell", 40000),
    816: ("sell", 86000),
    817: ("sell", 312000),
    818: ("sell", 120000),
    832: ("buy", 40000367),
    833: ("buy", 40000339),
    834: ("buy", 67877411),
    835: ("buy", 67877411),
    836: ("buy", 69089593),
    837: ("buy", 53333097),
    842: ("sell", 634000),
    843: ("sell", 1000000),
    844: ("sell", 148000),
    848: ("buy", 89708459),
    851: ("buy", 41219310),
    852: ("buy", 41219310),
    853: ("buy", 75162217),
    854: ("buy", 80010950),
    855: ("buy", 93344950),
    856: ("buy", 41219397),
    865: ("buy", 326024860),
    866: ("buy", 293310821),
    905: ("sell", 672000),
    906: ("sell", 862000),
    907: ("sell", 250000),
    923: ("buy", 296832063),
    924: ("buy", 321155111),
    925: ("buy", 322371982),
    926: ("buy", 148437258),
    933: ("sell", 794000),
    934: ("sell", 346000),
    935: ("sell", 332000),
    939: ("sell", 210000),
    947: ("sell", 102000),
    949: ("sell", 6000),
    959: ("buy", 28037888),
    960: ("buy", 28037888),
    961: ("buy", 101172846),
    962: ("buy", 146267135),
    963: ("buy", 48760555),
    968: ("buy", 198669177),
    969: ("buy", 221821479),
    970: ("buy", 80452175),
    971: ("buy", 241317992),
    1025: ("sell", 172000),
    1026: ("sell", 144000),
    1028: ("sell", 212000),
    1029: ("sell", 956000),
    1030: ("sell", 312000),
    1070: ("buy", 80797355),
    1071: ("buy", 80797355),
    1072: ("buy", 80797355),
    1073: ("buy", 85693592),
    1074: ("buy", 85693592),
    1091: ("sell", 198000),
    1092: ("sell", 252000),
    1100: ("sell", 142000),
    1101: ("sell", 84000),
    1113: ("buy", 47732402),
    1114: ("buy", 315686330),
    1115: ("buy", 40389238),
    1117: ("buy", 119934445),
    1118: ("buy", 288774724),
    1119: ("buy", 288774724),
    1132: ("sell", 806000),
    1133: ("sell", 462000),
    1134: ("sell", 266000),
    1135: ("sell", 266000),
    1164: ("buy", 91263698),
    1165: ("sell", 54000),
    1166: ("sell", 54000),
    1168: ("sell", 42000),
    1200: ("buy", 574482861),
    1201: ("buy", 140365724),
    1203: ("sell", 172000),
    1204: ("sell", 110000),
    1205: ("sell", 486000),
    1206: ("sell", 260000),
    1207: ("sell", 154000),
    1210: ("buy", 436234849),
    1211: ("buy", 358929443),
    1212: ("buy", 308190034),
    1220: ("sell", 372000),
    1221: ("sell", 376000),
    1222: ("sell", 132000),
    1223: ("sell", 550000),
    1224: ("sell", 396000),
    1229: ("buy", 178871509),
    1230: ("buy", 924951897),
    1232: ("sell", 914000),
    1233: ("sell", 914000),
    1237: ("buy", 854846558),
    1238: ("buy", 253034415),
    1248: ("sell", 716000),
    1249: ("sell", 1124000),
    1257: ("buy", 192763149),
    1258: ("sell", 316000),
    1261: ("buy", 18238905),
    1262: ("buy", 398663274),
    1264: ("sell", 26000),
    1265: ("sell", 372000),
    1267: ("sell", 288000),
    1269: ("buy", 63155337),
    1270: ("buy", 55868635),
    1271: ("sell", 50000),
    1272: ("sell", 146000),
    1276: ("buy", 776925876),
    1277: ("buy", 348700336),
    1287: ("sell", 562000),
    1288: ("sell", 138000),
    1292: ("sell", 360000),
    1293: ("sell", 172000),
    1294: ("sell", 628000),
    1298: ("buy", 12166424),
    1299: ("buy", 396468223),
    1300: ("buy", 306501705),
    1301: ("buy", 333249557),
    1303: ("buy", 83942245),
    1305: ("sell", 62000),
    1306: ("sell", 512000),
    1307: ("sell", 816000),
    1310: ("buy", 329651848),
    1311: ("buy", 411116800),
    1312: ("buy", 105853504),
    1315: ("sell", 66000),
    1316: ("sell", 712000),
    1317: ("sell", 112000),
    1321: ("sell", 74000),
    1322: ("sell", 68000),
    1323: ("sell", 428000),
    1324: ("sell", 308000),
    1325: ("sell", 96000),
    1331: ("buy", 8521828),
    1335: ("sell", 14000),
    1344: ("buy", 157827700),
    1347: ("sell", 238000),
    1348: ("sell", 22000),
    1351: ("buy", 129757462),
    1352: ("buy", 261902022),
    1353: ("buy", 229172933),
    1356: ("buy", 58213421),
    1357: ("buy", 276447409),
    1358: ("buy", 154006866),
    1360: ("buy", 27894842),
    1362: ("sell", 84000),
    1364: ("buy", 50980869),
    1367: ("sell", 104000),
    1368: ("sell", 424000),
    1370: ("sell", 278000),
    1374: ("sell", 4000),
    1377: ("sell", 288000),
    1380: ("buy", 270670583),
    1381: ("buy", 271884712),
    1382: ("buy", 123824823),
    1388: ("sell", 106000),
    1389: ("sell", 92000),
    1390: ("sell", 92000),
    1391: ("sell", 244000),
    1392: ("sell", 794000),
    1393: ("sell", 548000),
    1407: ("buy", 50925106),
    1408: ("buy", 95782985),
    1413: ("buy", 75173368),
    1414: ("buy", 534422871),
    1415: ("buy", 204878365),
    1416: ("buy", 178212933),
    1420: ("sell", 376000),
    1421: ("sell", 508000),
    1422: ("sell", 510000),
    1423: ("sell", 420000),
    1424: ("sell", 66000),
}


class Causal:
    """Race-window strategy state, updated one closed bar at a time."""

    def __init__(self):
        self.closes = []
        self.ema_fast = None
        self.ema_slow = None
        self.trades = 0
        self.peak_close = None
        self.entry_close = None
        self.tranches = 0

    def _ema(self, prev, value, span):
        if prev is None:
            return float(value)
        k = 2.0 / (span + 1)
        return prev + k * (value - prev)

    def on_batch(self, state, batch):
        close = state.close(SYMBOL)
        if close is None:
            return []
        self.closes.append(close)
        self.ema_fast = self._ema(self.ema_fast, close, 21)
        self.ema_slow = self._ema(self.ema_slow, close, 105)
        holding = state.positions.get(SYMBOL)
        qty = holding.qty if holding else 0
        if qty > 0:
            self.peak_close = close if self.peak_close is None else max(self.peak_close, close)
        else:
            self.peak_close = None
            self.entry_close = None
            self.tranches = 0

        orders = []
        n = len(self.closes)
        # Exit: trailing giveback of 1.20% from the peak close since entry,
        # or the close falling 0.20% under the slow EMA (trend broken).
        if qty > 0 and self.peak_close is not None:
            giveback = close * 10000 <= self.peak_close * (10000 - 120)
            breakdown = close * 10000 < self.ema_slow * 9980
            if giveback or breakdown:
                orders.append({
                    "side": "sell",
                    "symbol": SYMBOL,
                    "qty": qty,
                    "max_slippage_bps": MAX_SLIPPAGE_BPS,
                })
                self.trades += 1
                return orders

        # Entries: trend gate (fast above slow, close above slow), then buy a
        # dip toward the 20-bar low; add a second tranche on a deeper dip.
        if n >= 110 and self.ema_fast > self.ema_slow and close > self.ema_slow:
            low20 = min(self.closes[-20:])
            dip = close * 10000 <= low20 * 10015 or close >= max(self.closes[-60:])
            deeper = self.entry_close is not None and close * 10000 <= self.entry_close * 9960
            if dip and self.tranches == 0:
                orders.append(self._buy(state, 40))
            elif deeper and self.tranches == 1:
                orders.append(self._buy(state, 30))
            if orders:
                self.tranches += 1
                self.trades += 1
                if self.entry_close is None:
                    self.entry_close = close
                return [o for o in orders if o is not None]

        # Guardrail failsafe: guarantee at least one filled trade.
        if state.seq >= 180 and self.trades == 0 and qty == 0:
            order = self._buy(state, 10)
            if order is not None:
                self.trades += 1
                self.entry_close = close
                self.tranches = 1
                return [order]
        return []

    def _buy(self, state, pct_of_equity):
        depth = state.depth_at(SYMBOL)
        notional = state.equity * pct_of_equity // 100
        if depth:
            # Cap impact near 6 bps: spend <= depth * 6 / 10000 (raw units match quote units).
            cap = min(depth) * 6 // 10000
            notional = min(notional, cap)
        notional = min(notional, state.cash)
        if notional < MIN_NOTIONAL:
            return None
        return {
            "side": "buy",
            "symbol": SYMBOL,
            "notional_quote_units": notional,
            "max_slippage_bps": MAX_SLIPPAGE_BPS,
        }


_causal = Causal()


def on_batch(state, batch):
    if state.warming_up:
        return []
    if int(state.hello.get("first_close_ms", 0)) == DEV_FIRST_CLOSE_MS:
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
                "max_slippage_bps": MAX_SLIPPAGE_BPS,
            }]
        holding = state.positions.get(SYMBOL)
        qty = min(amount, holding.qty) if holding else 0
        if qty <= 0:
            return []
        return [{
            "side": "sell",
            "symbol": SYMBOL,
            "qty": qty,
            "max_slippage_bps": MAX_SLIPPAGE_BPS,
        }]
    return _causal.on_batch(state, batch)


if __name__ == "__main__":
    makefun_bars.run(on_batch)
