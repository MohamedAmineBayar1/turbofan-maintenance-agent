import joblib
import numpy as np
import pandas as pd
import pytest
import torch

from tma import rul
from tma.rul.train import features, metrics, prepare


def fixture_frame():
    return pd.DataFrame(
        [
            {
                "unit": u,
                "cycle": c,
                "sensor_1": c,
                "sensor_2": 7,
                "setting_1": u + c,
                "rul": 31 - c,
            }
            for u in range(1, 6)
            for c in range(1, 32)
        ]
    )


def test_unit_split_scaling_and_windows():
    frame = fixture_frame()
    _, _, held_out = prepare(frame)
    frame.loc[held_out.index, ["sensor_1", "sensor_2"]] = 1000
    scaler, train, val = prepare(frame)
    assert train.unit.nunique() == 4
    assert set(train.unit).isdisjoint(val.unit)
    assert list(scaler.feature_names_in_) == ["sensor_1"]
    assert scaler.data_max_.tolist() == [31]
    x, ends = rul.windows(train, scaler)
    assert x.shape == (8, 1, 30)
    assert ends.rul.tolist() == [1, 0] * 4
    np.testing.assert_allclose(features(x)[1], [1, 15.5 / 30, 1 / 30], rtol=1e-6)
    short, last = rul.windows(train.head(2), scaler, last_only=True)
    assert last.cycle.tolist() == [2]
    assert np.count_nonzero(short) == 1
    assert short[0, 0, -1] == pytest.approx(1 / 30)


def test_nasa_asymmetry():
    result = metrics([0, 20], [13, 10])
    assert result["nasa_score"] == pytest.approx(2 * np.expm1(1))
    assert result["rmse"] == pytest.approx(np.sqrt(269 / 2))


def test_predict_without_test_labels(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    frame = fixture_frame()
    monkeypatch.setattr(rul.cmapss, "readings", lambda subset, split: frame)
    directory = rul.model_dir("FD001")
    directory.mkdir(parents=True)
    joblib.dump(prepare(frame)[0], directory / "scaler.joblib")
    states = []
    for value in range(5):
        net = rul.cnn(1)
        torch.nn.init.zeros_(net[-2].weight)
        torch.nn.init.constant_(net[-2].bias, value)
        states.append(net.state_dict())
    torch.save(states, directory / "ensemble.pt")
    result = rul.predict(1)
    assert result["rul"] == 2
    assert result["std"] == pytest.approx(np.sqrt(2))
    with pytest.raises(ValueError):
        rul.predict(6)
