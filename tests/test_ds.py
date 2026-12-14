import pandas as pd
import pytest

import abtest
import analysis
import forecast
import stats_utils


@pytest.fixture(scope="module")
def orders():
    return analysis.clean_orders(analysis.load_raw("data/orders.csv"))


def test_clean_orders_row_count(orders):
    assert len(orders) == 1196


def test_pct_change_uses_old_value():
    assert stats_utils.pct_change(200, 250) == 25.0


def test_sample_size_per_group():
    assert abtest.sample_size_per_group(0.04, 0.008) == 10317


def test_forecast_split():
    train, test = forecast.time_split(forecast.load_weekly())
    assert (len(train), len(test)) == (88, 16)


# ---- my own tests below ----

# AI-assisted (Gemini), checked by me
def test_pct_change_decrease():
    assert stats_utils.pct_change(250, 200) == -20.0


def test_sample_std():
    assert stats_utils.sample_std([2, 4, 4, 4, 5, 5, 7, 9]) == 2.138


def test_proportion_ci():
    assert stats_utils.proportion_ci(48, 1200) == (0.0289, 0.0511)


def test_two_sided_p_negative_and_zero():
    assert stats_utils.two_sided_p(1.96) == 0.05
    assert stats_utils.two_sided_p(-2.896) == 0.0038
    assert stats_utils.two_sided_p(0) == 1.0


def test_bonferroni_caps_at_one():
    assert stats_utils.bonferroni([0.0001, 0.1343, 0.0384]) == [0.0003, 0.4029, 0.1152]
    assert stats_utils.bonferroni([0.02, 0.5]) == [0.04, 1.0]


def test_stats_utils_mape_skips_zero():
    assert stats_utils.mape([100, 0, 200], [90, 5, 230]) == 12.5


def test_clean_orders_does_not_mutate_input():
    raw = analysis.load_raw("data/orders.csv")
    snapshot = raw.copy()
    _ = analysis.clean_orders(raw)
    pd.testing.assert_frame_equal(raw, snapshot)


def test_kpis_and_late_rate_table(orders):
    k = analysis.kpis(orders)
    assert k["revenue"] == 2926610
    assert k["aov"] == 2447.0
    tbl = analysis.late_rate_table(orders)
    assert list(tbl.columns) == ["Tamil Nadu", "Other South", "Rest of India", "All"]
    assert tbl.loc["SwiftShip", "All"] == 15.9


def test_load_raw_missing_file_raises(tmp_path):
    missing = tmp_path / "does_not_exist.csv"
    with pytest.raises(FileNotFoundError):
        analysis.load_raw(str(missing))


def test_abtest_srm_and_proportion():
    assert abtest.srm_check(5000, 5300) == 0.0031
    res = abtest.proportion_test(200, 5000, 250, 5000)
    assert res["z"] == 2.412
    assert res["p_value"] == 0.0159


def test_abtest_main_output(capsys):
    rc = abtest.main([])
    captured = capsys.readouterr().out
    assert rc == 0
    assert "SRM p-value 0.8162" in captured


def test_forecast_mae_mape_and_what_if():
    assert forecast.mae([10, 20], [12, 17]) == 2.5
    assert forecast.mape([100, 200], [110, 180]) == 10.0
    df = forecast.load_weekly()
    full_model = forecast.fit_model(df)
    assert forecast.what_if(full_model, 107, 1, 25, 15) == (721, 680, 761)
