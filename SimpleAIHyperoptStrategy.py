# --- Freqtrade AI-Friendly Hyperopt Strategy (v2) ---
# Improvements over v1:
#   - startup_candle_count: prevents NaN signals on early bars
#   - process_only_new_candles: runs only on closed candles (performance + correctness)
#   - ROI + stoploss calibrated for 15m (realistic 2-4% targets, 4% hard stop)
#   - TEMA periods are CategoricalParameters — now fully hyperoptable
#   - TEMA crossover detection using .shift(1) — fires once per cross, not every trend bar
#   - Exit uses OR logic — RSI overbought OR TEMA cross (was AND, too restrictive)
#   - Explicit use_exit_signal / exit_profit_only declarations
#   - NaN guards on all entry/exit conditions

import numpy as np
import pandas as pd
from pandas import DataFrame
from functools import reduce
import talib.abstract as ta
from freqtrade.strategy import IStrategy, IntParameter, DecimalParameter, CategoricalParameter


class SimpleAIHyperoptStrategy(IStrategy):
    INTERFACE_VERSION = 3

    # Enable shorting for futures
    can_short = True

    timeframe = '15m'

    # Warmup candles: TEMA-30 needs ~3*30=90 bars to stabilize; 120 is a safe buffer.
    # Without this, early bars produce NaN indicators and bogus signals.
    startup_candle_count: int = 120

    # Only execute strategy logic on newly closed candles — not on every tick.
    # Prevents mid-candle signal noise and unnecessary CPU usage.
    process_only_new_candles = True

    # Calibrated for 15m: realistic 2-4% swings, not 20%.
    # Tiered ROI takes profit progressively to lock in gains as time extends.
    minimal_roi = {
        "0":   0.04,   # 4% — take profit immediately on sharp moves
        "30":  0.03,   # 3% after 30 min (2 candles)
        "60":  0.02,   # 2% after 1 hour
        "120": 0.01,   # 1% after 2 hours — exit at reduced expectation
    }

    # 4% hard stop — wide enough to survive brief wicks, tight enough to cut real losers
    stoploss = -0.04

    # Trailing stop: locks in profit once up 2%, trails from 2.5% offset.
    # trailing_only_offset_is_reached prevents premature stop-outs before the trend matures.
    trailing_stop = True
    trailing_stop_positive = 0.02
    trailing_stop_positive_offset = 0.025
    trailing_only_offset_is_reached = True

    # Explicitly enable exit signal logic so populate_exit_trend is never silently ignored
    use_exit_signal = True
    exit_profit_only = False   # Allow exit signals to fire even if trade is not yet profitable

    # --- Hyperoptable Parameters ---

    # TEMA periods — CategoricalParameter lets hyperopt pick from discrete valid values.
    # Computing all candidates upfront in populate_indicators avoids re-computation per trial.
    # Fast period must always be smaller than slow; hyperopt does not enforce this constraint,
    # so the entry conditions handle it implicitly (fast > slow on an identical period = no cross).
    tema_fast_period = CategoricalParameter([5, 7, 9, 12], default=9, space="buy", optimize=True)
    tema_slow_period = CategoricalParameter([18, 21, 25, 30], default=21, space="buy", optimize=True)

    # Long entry thresholds
    buy_adx = DecimalParameter(15.0, 45.0, default=25.0, space="buy", optimize=True)
    buy_rsi_max = IntParameter(40, 70, default=60, space="buy", optimize=True)

    # Long exit threshold
    sell_rsi = IntParameter(65, 90, default=75, space="sell", optimize=True)

    # Short entry thresholds
    short_adx = DecimalParameter(15.0, 45.0, default=25.0, space="buy", optimize=True)
    short_rsi_min = IntParameter(30, 60, default=45, space="buy", optimize=True)

    # Short exit threshold
    exit_short_rsi = IntParameter(10, 35, default=25, space="sell", optimize=True)

    def populate_indicators(self, dataframe: DataFrame, metadata: dict) -> DataFrame:
        """
        Pre-compute all candidate TEMA periods so hyperopt can select among them
        without re-running indicator calculations per trial. RSI and ADX are computed
        once since their periods are fixed.
        """
        # Momentum & trend strength
        dataframe['rsi'] = ta.RSI(dataframe, timeperiod=14)
        dataframe['adx'] = ta.ADX(dataframe, timeperiod=14)

        # Pre-compute TEMA for all candidate fast and slow periods
        for period in [5, 7, 9, 12, 18, 21, 25, 30]:
            dataframe[f'tema_{period}'] = ta.TEMA(dataframe, timeperiod=period)

        # Volume filter — 24-candle rolling mean with NaN fill to avoid indicator warnings
        dataframe['volume_mean'] = dataframe['volume'].rolling(window=24).mean().fillna(0)

        return dataframe

    def populate_entry_trend(self, dataframe: DataFrame, metadata: dict) -> DataFrame:
        """
        Entry signals for long and short positions.
        Uses .shift(1) crossover detection — signal fires exactly once per cross,
        not on every bar during an ongoing trend.
        """
        fast_col = f'tema_{self.tema_fast_period.value}'
        slow_col = f'tema_{self.tema_slow_period.value}'

        # --- Long Entry ---
        # Crossover: fast TEMA just crossed above slow TEMA on this bar
        tema_cross_up = (
            (dataframe[fast_col] > dataframe[slow_col]) &
            (dataframe[fast_col].shift(1) <= dataframe[slow_col].shift(1))
        )

        long_conditions = [
            dataframe[fast_col].notna(),
            dataframe[slow_col].notna(),
            dataframe['rsi'].notna(),
            tema_cross_up,
            dataframe['adx'] > self.buy_adx.value,          # Trend has sufficient strength
            dataframe['rsi'] < self.buy_rsi_max.value,       # Not yet overbought at entry
            dataframe['volume'] > dataframe['volume_mean'],  # Volume confirms the move
        ]

        dataframe.loc[
            reduce(lambda x, y: x & y, long_conditions),
            'enter_long'
        ] = 1

        # --- Short Entry ---
        # Crossover: fast TEMA just crossed below slow TEMA on this bar
        tema_cross_down = (
            (dataframe[fast_col] < dataframe[slow_col]) &
            (dataframe[fast_col].shift(1) >= dataframe[slow_col].shift(1))
        )

        short_conditions = [
            dataframe[fast_col].notna(),
            dataframe[slow_col].notna(),
            dataframe['rsi'].notna(),
            tema_cross_down,
            dataframe['adx'] > self.short_adx.value,        # Trend has sufficient strength
            dataframe['rsi'] > self.short_rsi_min.value,    # Not yet oversold at entry
            dataframe['volume'] > dataframe['volume_mean'],
        ]

        dataframe.loc[
            reduce(lambda x, y: x & y, short_conditions),
            'enter_short'
        ] = 1

        return dataframe

    def populate_exit_trend(self, dataframe: DataFrame, metadata: dict) -> DataFrame:
        """
        Exit signals for long and short positions.
        Uses OR logic — either RSI exhaustion OR TEMA cross triggers the exit.
        The trailing stop handles the rest (don't need both conditions simultaneously).
        """
        fast_col = f'tema_{self.tema_fast_period.value}'
        slow_col = f'tema_{self.tema_slow_period.value}'

        # --- Long Exit ---
        # Exit if RSI is overbought OR TEMA has crossed back down (trend reversal)
        long_exit_conditions = [
            dataframe['volume'] > 0,
            (
                (dataframe['rsi'] > self.sell_rsi.value) |         # Momentum exhausted
                (dataframe[fast_col] < dataframe[slow_col])        # Trend reversed
            ),
        ]

        dataframe.loc[
            reduce(lambda x, y: x & y, long_exit_conditions),
            'exit_long'
        ] = 1

        # --- Short Exit ---
        # Exit if RSI is oversold OR TEMA has crossed back up (trend reversal)
        short_exit_conditions = [
            dataframe['volume'] > 0,
            (
                (dataframe['rsi'] < self.exit_short_rsi.value) |   # Momentum exhausted
                (dataframe[fast_col] > dataframe[slow_col])        # Trend reversed
            ),
        ]

        dataframe.loc[
            reduce(lambda x, y: x & y, short_exit_conditions),
            'exit_short'
        ] = 1

        return dataframe
