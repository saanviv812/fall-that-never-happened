import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from reasons import sentences, text_of


def test_finds_the_sentence_and_leaves_the_rest():
    page = ("<p>We sell software.</p><p>The results of the sold business are shown as discontinued operations for all periods&nbsp;presented. "
            "Our offices are in New York and we have many employees in other cities.</p><script>discontinued operations for all periods presented in a script</script>")
    assert sentences(text_of(page)) == ["The results of the sold business are shown as discontinued operations for all periods presented."]
