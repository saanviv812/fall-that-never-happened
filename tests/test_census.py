import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from census import judge, scale_error


def test_ibm_mixed_versions_reverse_the_direction():
    fair = [57.35 / 55.18 - 1]
    assert judge(57.35 / 73.62 - 1, fair) == {"wrong_direction": True, "wrong_number": True}
    assert judge(57.35 / 55.18 - 1, fair) == {"wrong_direction": False, "wrong_number": False}


def test_any_fair_answer_is_accepted():
    assert not judge(-0.05, [0.02, -0.05])["wrong_direction"]
    assert not judge(-0.05, [0.02, -0.05])["wrong_number"]


def test_small_difference_is_not_a_wrong_number():
    assert not judge(0.105, [0.10])["wrong_number"]


def test_scale_errors():
    assert scale_error(5_000, 5_000_000)
    assert scale_error(5, 5_000_000)
    assert not scale_error(55.18, 73.62)
