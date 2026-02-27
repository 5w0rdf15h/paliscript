"""Tests for paliscript — Pali script transliteration.

Run: pytest tests/ -v
"""

import pytest

from paliscript import (
    AspirationStyle, to_iast, to_thai, sinhala_to_iast, iast_to_sinhala,
)


# -----------------------------------------------------------------------
# Thai → IAST  (dotted-H aspiration)
# -----------------------------------------------------------------------

class TestToIastDottedH:
    """Thai Pali → IAST with dotted-H aspiration (default)."""

    @pytest.mark.parametrize("thai, expected", [
        ("กุสลา ธมฺมา", "kusalā dḣammā"),
        ("นโม ตสฺส",     "namo tassa"),
        ("เมตฺตา",       "mettā"),
        ("พุทฺโธ",       "buddḣo"),
    ], ids=["kusala-dhamma", "namo-tassa", "metta", "buddho"])
    def test_phrases(self, thai, expected):
        assert to_iast(thai) == expected

    def test_left_vowel_e(self):
        assert to_iast("เก") == "ke"

    def test_left_vowel_o(self):
        assert to_iast("โก") == "ko"

    def test_oang_with_vowel(self):
        """O'Ang + ā → just ā (O'Ang disappears)."""
        assert to_iast("อา") == "ā"

    def test_oang_bare(self):
        """Bare O'Ang → empty string."""
        assert to_iast("อ") == ""

    def test_digits(self):
        assert to_iast("๑๒๓") == "123"

    def test_all_digits(self):
        assert to_iast("๐๑๒๓๔๕๖๗๘๙") == "0123456789"

    def test_empty(self):
        assert to_iast("") == ""

    def test_whitespace_passthrough(self):
        assert to_iast("  ") == "  "

    def test_inherent_a_bare_consonant(self):
        """Bare consonant (no vowel sign, no phinthu) → inherent 'a'."""
        assert to_iast("ก") == "ka"

    def test_inherent_a_before_consonant(self):
        """Consonant before another consonant without phinthu → inherent 'a'."""
        assert to_iast("กก") == "kaka"

    def test_phinthu_suppresses_inherent_a(self):
        """Phinthu between consonants suppresses the inherent 'a'."""
        assert to_iast("กฺก") == "kka"


# -----------------------------------------------------------------------
# Thai → IAST  (digraph aspiration)
# -----------------------------------------------------------------------

class TestToIastDigraph:
    """Thai Pali → IAST with digraph aspiration."""

    def test_kusala_dhamma(self):
        assert to_iast("กุสลา ธมฺมา", aspiration=AspirationStyle.DIGRAPH) == "kusalā dhammā"

    def test_buddho(self):
        assert to_iast("พุทฺโธ", aspiration=AspirationStyle.DIGRAPH) == "buddho"


# -----------------------------------------------------------------------
# IAST → Thai  (dotted-H aspiration)
# -----------------------------------------------------------------------

class TestToThaiDottedH:
    """IAST → Thai Pali with dotted-H aspiration (default)."""

    @pytest.mark.parametrize("iast, expected", [
        ("kusalā dḣammā", "กุสลา ธมฺมา"),
        ("namo tassa",     "นโม ตสฺส"),
        ("mettā",          "เมตฺตา"),
        ("buddḣo",         "พุทฺโธ"),
    ], ids=["kusala-dhamma", "namo-tassa", "metta", "buddho"])
    def test_phrases(self, iast, expected):
        assert to_thai(iast) == expected

    def test_left_vowel_e(self):
        assert to_thai("ke") == "เก"

    def test_left_vowel_o(self):
        assert to_thai("ko") == "โก"

    def test_oang_aa(self):
        """ā (word-initial long vowel) → อา."""
        assert to_thai("ā") == "อา"

    def test_digits(self):
        assert to_thai("123") == "๑๒๓"


# -----------------------------------------------------------------------
# IAST → Thai  (digraph aspiration)
# -----------------------------------------------------------------------

class TestToThaiDigraph:
    """IAST → Thai Pali with digraph aspiration."""

    def test_kusala_dhamma(self):
        assert to_thai("kusalā dhammā", aspiration=AspirationStyle.DIGRAPH) == "กุสลา ธมฺมา"

    def test_buddho(self):
        assert to_thai("buddho", aspiration=AspirationStyle.DIGRAPH) == "พุทฺโธ"


# -----------------------------------------------------------------------
# Round-trip: Thai → IAST → Thai
# -----------------------------------------------------------------------

class TestRoundTrip:
    """to_thai(to_iast(thai)) should recover the original Thai text."""

    @pytest.mark.parametrize("thai", [
        "กุสลา ธมฺมา",
        "นโม ตสฺส",
        "เมตฺตา",
        "พุทฺโธ",
        "อา",
        "เก",
        "โก",
        "๑๒๓",
    ], ids=[
        "kusala-dhamma", "namo-tassa", "metta", "buddho",
        "oang-aa", "left-e", "left-o", "digits",
    ])
    def test_roundtrip(self, thai):
        assert to_thai(to_iast(thai)) == thai

    @pytest.mark.parametrize("thai", [
        "กุสลา ธมฺมา",
        "พุทฺโธ",
    ], ids=["kusala-dhamma", "buddho"])
    def test_roundtrip_digraph(self, thai):
        """Round-trip through digraph mode."""
        iast = to_iast(thai, aspiration=AspirationStyle.DIGRAPH)
        assert to_thai(iast, aspiration=AspirationStyle.DIGRAPH) == thai


# -----------------------------------------------------------------------
# All 33 consonants
# -----------------------------------------------------------------------

class TestConsonantMappings:
    """Verify each consonant maps correctly in both directions."""

    @pytest.mark.parametrize("thai, iast_dotted", [
        ("ก", "k"),
        ("ข", "kḣ"),
        ("ค", "g"),
        ("ฆ", "gḣ"),
        ("ง", "ṃ"),
        ("จ", "c"),
        ("ฉ", "cḣ"),
        ("ช", "j"),
        ("ฌ", "jḣ"),
        ("ญ", "ñ"),
        ("ฏ", "ṭ"),
        ("ฐ", "ṭḣ"),
        ("ฑ", "ḍ"),
        ("ฒ", "ḍḣ"),
        ("ณ", "ṇ"),
        ("ต", "t"),
        ("ถ", "tḣ"),
        ("ท", "d"),
        ("ธ", "dḣ"),
        ("น", "n"),
        ("ป", "p"),
        ("ผ", "pḣ"),
        ("พ", "b"),
        ("ภ", "bḣ"),
        ("ม", "m"),
        ("ย", "y"),
        ("ร", "r"),
        ("ล", "l"),
        ("ว", "v"),
        ("ส", "s"),
        ("ห", "h"),
        ("ฬ", "ḷ"),
    ])
    def test_consonant_to_iast(self, thai, iast_dotted):
        """Single Thai consonant → IAST consonant + inherent 'a'."""
        assert to_iast(thai) == iast_dotted + "a"


# -----------------------------------------------------------------------
# All 10 vowels
# -----------------------------------------------------------------------

class TestVowelMappings:
    """Verify vowel signs map correctly with a consonant carrier."""

    @pytest.mark.parametrize("thai, iast", [
        ("กะ", "ka"),      # sara a (explicit short a — same as inherent)
        ("กั", "kạ"),      # mai han akat
        ("กา", "kā"),      # sara aa
        ("กิ", "ki"),      # sara i
        ("กี", "kī"),      # sara ii
        ("กุ", "ku"),      # sara u
        ("กู", "kū"),      # sara uu
        ("เก", "ke"),      # sara e (left vowel)
        ("โก", "ko"),      # sara o (left vowel)
    ])
    def test_vowel_to_iast(self, thai, iast):
        assert to_iast(thai) == iast


# -----------------------------------------------------------------------
# Special marks
# -----------------------------------------------------------------------

class TestSpecialMarks:
    """Verify special mark mappings."""

    @pytest.mark.parametrize("thai, iast", [
        ("\u0E48", "\u02CD"),   # mai ek → ˍ
        ("\u0E49", "\u2193"),   # mai tho → ↓
        ("\u0E4A", "\u02C9"),   # mai tri → ˉ
        ("\u0E4B", "\u2191"),   # mai chattawa → ↑
        ("\u0E4C", "\u2260"),   # thanthakhat → ≠
        ("\u0E2F", "\u00A7"),   # paiyannoi → §
    ])
    def test_special_to_iast(self, thai, iast):
        assert to_iast(thai) == iast

    @pytest.mark.parametrize("thai, iast", [
        ("\u0E48", "\u02CD"),
        ("\u0E49", "\u2193"),
        ("\u0E4A", "\u02C9"),
        ("\u0E4B", "\u2191"),
        ("\u0E4C", "\u2260"),
        ("\u0E2F", "\u00A7"),
    ])
    def test_special_to_thai(self, thai, iast):
        assert to_thai(iast) == thai


# -----------------------------------------------------------------------
# Edge cases
# -----------------------------------------------------------------------

class TestEdgeCases:
    """Edge cases and boundary conditions."""

    def test_mixed_pali_and_punctuation(self):
        """Punctuation passes through unchanged."""
        assert to_iast("กุ.") == "ku."

    def test_newlines_passthrough(self):
        assert to_iast("ก\nก") == "ka\nka"

    def test_consecutive_spaces(self):
        assert to_iast("ก  ก") == "ka  ka"

    def test_word_initial_vowel_gets_oang(self):
        """Word-initial vowel in IAST → O'Ang prefix in Thai."""
        assert to_thai("ā") == "อา"

    def test_consecutive_vowels_get_oang(self):
        """Two vowels in sequence → O'Ang inserted between them."""
        # āā → อาอา (each ā gets its own O'Ang carrier)
        assert to_thai("āā") == "อาอา"


# -----------------------------------------------------------------------
# Sinhala → IAST
# -----------------------------------------------------------------------

class TestSinhalaToIast:
    """Sinhala → IAST conversion."""

    @pytest.mark.parametrize("sinhala, expected", [
        ("කුසලා ධම්මා", "kusalā dḣammā"),
        ("නමො තස්ස", "namo tassa"),
        ("මෙත්තා", "mettā"),
        ("බුද්ධො", "buddḣo"),
    ], ids=["kusala-dhamma", "namo-tassa", "metta", "buddho"])
    def test_phrases(self, sinhala, expected):
        assert sinhala_to_iast(sinhala) == expected

    def test_digraph_output(self):
        result = sinhala_to_iast("කුසලා ධම්මා", aspiration=AspirationStyle.DIGRAPH)
        assert result == "kusalā dhammā"

    def test_standalone_vowel_initial(self):
        """Word-initial standalone vowel."""
        assert sinhala_to_iast("අ") == "a"
        assert sinhala_to_iast("ආ") == "ā"

    def test_dependent_vowel_u(self):
        """Dependent vowel u after consonant."""
        assert sinhala_to_iast("කු") == "ku"

    def test_dependent_vowel_aa(self):
        """Dependent vowel ā after consonant."""
        assert sinhala_to_iast("කා") == "kā"

    def test_virama_cluster(self):
        """Virama suppresses inherent vowel in consonant cluster."""
        assert sinhala_to_iast("ස්ස") == "ssa"

    def test_anusvara(self):
        """Anusvara → ṃ."""
        assert sinhala_to_iast("සං") == "saṃ"

    def test_empty(self):
        assert sinhala_to_iast("") == ""

    def test_whitespace_passthrough(self):
        assert sinhala_to_iast("  ") == "  "

    @pytest.mark.parametrize("sinhala, iast", [
        ("ක", "ka"),     # k
        ("ඛ", "kḣa"),    # kh
        ("ග", "ga"),     # g
        ("ඝ", "gḣa"),    # gh
        ("ච", "ca"),     # c
        ("ඡ", "cḣa"),    # ch
        ("ජ", "ja"),     # j
        ("ඣ", "jḣa"),    # jh
        ("ට", "ṭa"),     # ṭ
        ("ඨ", "ṭḣa"),    # ṭh
        ("ඩ", "ḍa"),     # ḍ
        ("ඪ", "ḍḣa"),    # ḍh
        ("ත", "ta"),     # t
        ("ථ", "tḣa"),    # th
        ("ද", "da"),     # d
        ("ධ", "dḣa"),    # dh
        ("ප", "pa"),     # p
        ("ඵ", "pḣa"),    # ph
        ("බ", "ba"),     # b
        ("භ", "bḣa"),    # bh
        ("ම", "ma"),     # m
        ("ය", "ya"),     # y
        ("ර", "ra"),     # r
        ("ල", "la"),     # l
        ("ව", "va"),     # v
        ("ස", "sa"),     # s
        ("හ", "ha"),     # h
    ])
    def test_consonant_to_iast(self, sinhala, iast):
        """Single Sinhala consonant → IAST consonant + inherent 'a'."""
        assert sinhala_to_iast(sinhala) == iast


# -----------------------------------------------------------------------
# IAST → Sinhala
# -----------------------------------------------------------------------

class TestIastToSinhala:
    """IAST → Sinhala conversion."""

    @pytest.mark.parametrize("iast, expected", [
        ("kusalā dḣammā", "කුසලා ධම්මා"),
        ("namo tassa", "නමො තස්ස"),
        ("mettā", "මෙත්තා"),
        ("buddḣo", "බුද්ධො"),
    ], ids=["kusala-dhamma", "namo-tassa", "metta", "buddho"])
    def test_phrases(self, iast, expected):
        assert iast_to_sinhala(iast) == expected

    def test_digraph_input(self):
        result = iast_to_sinhala("kusalā dhammā", aspiration=AspirationStyle.DIGRAPH)
        assert result == "කුසලා ධම්මා"

    def test_word_initial_vowel(self):
        """Word-initial vowel → standalone Sinhala vowel."""
        assert iast_to_sinhala("āloka") == "ආලොක"

    def test_consonant_cluster(self):
        """Consecutive consonants get virama between them."""
        assert iast_to_sinhala("ssa") == "ස්ස"

    def test_empty(self):
        assert iast_to_sinhala("") == ""


# -----------------------------------------------------------------------
# Sinhala round-trip: Sinhala → IAST → Sinhala
# -----------------------------------------------------------------------

class TestSinhalaRoundTrip:
    """iast_to_sinhala(sinhala_to_iast(text)) should recover the original."""

    @pytest.mark.parametrize("sinhala", [
        "කුසලා ධම්මා",
        "නමො තස්ස",
        "මෙත්තා",
        "බුද්ධො",
    ], ids=["kusala-dhamma", "namo-tassa", "metta", "buddho"])
    def test_roundtrip(self, sinhala):
        assert iast_to_sinhala(sinhala_to_iast(sinhala)) == sinhala


# -----------------------------------------------------------------------
# Cross-script: Thai → IAST → Sinhala
# -----------------------------------------------------------------------

class TestCrossScript:
    """Thai Pali → IAST → Sinhala pipeline."""

    @pytest.mark.parametrize("thai, expected_sinhala", [
        ("กุสลา ธมฺมา", "කුසලා ධම්මා"),
        ("นโม ตสฺส", "නමො තස්ස"),
        ("เมตฺตา", "මෙත්තා"),
        ("พุทฺโธ", "බුද්ධො"),
    ], ids=["kusala-dhamma", "namo-tassa", "metta", "buddho"])
    def test_thai_to_sinhala(self, thai, expected_sinhala):
        """Thai → IAST → Sinhala should produce valid Sinhala."""
        iast = to_iast(thai)
        assert iast_to_sinhala(iast) == expected_sinhala


# -----------------------------------------------------------------------
# Sutta phrase triplets: Thai ↔ IAST ↔ Sinhala
# -----------------------------------------------------------------------
#
# Canonical Pali phrases verified across all three scripts.
# IAST source: bilara-data (github.com/suttacentral/bilara-data),
# Mahasangiti edition, Dhammapada / standard Pali formulae.
# Digraph aspiration (kh, dh, etc.) matches bilara conventions.

_SUTTA_TRIPLETS = [
    # (IAST digraph, Thai, Sinhala, test-id)
    ("kusalā dhammā",   "กุสลา ธมฺมา",   "කුසලා ධම්මා",   "kusala-dhamma"),
    ("namo tassa",       "นโม ตสฺส",       "නමො තස්ස",       "namo-tassa"),
    ("mettā",            "เมตฺตา",         "මෙත්තා",         "metta"),
    ("buddho",           "พุทฺโธ",         "බුද්ධො",         "buddho"),
    ("nibbāna",          "นิพฺพาน",        "නිබ්බාන",        "nibbana"),
    ("sīla",             "สีล",            "සීල",             "sila"),
    ("dukkha",           "ทุกฺข",          "දුක්ඛ",          "dukkha"),
    ("sabbe dhammā",     "สพฺเพ ธมฺมา",   "සබ්බෙ ධම්මා",   "sabbe-dhamma"),
]


class TestSuttaTriplets:
    """Verify canonical Pali phrases across all three scripts."""

    @pytest.mark.parametrize("iast, thai, sinhala", [
        (i, t, s) for i, t, s, _ in _SUTTA_TRIPLETS
    ], ids=[x[3] for x in _SUTTA_TRIPLETS])
    def test_iast_to_thai(self, iast, thai, sinhala):
        assert to_thai(iast, aspiration=AspirationStyle.DIGRAPH) == thai

    @pytest.mark.parametrize("iast, thai, sinhala", [
        (i, t, s) for i, t, s, _ in _SUTTA_TRIPLETS
    ], ids=[x[3] for x in _SUTTA_TRIPLETS])
    def test_thai_to_iast(self, iast, thai, sinhala):
        assert to_iast(thai, aspiration=AspirationStyle.DIGRAPH) == iast

    @pytest.mark.parametrize("iast, thai, sinhala", [
        (i, t, s) for i, t, s, _ in _SUTTA_TRIPLETS
    ], ids=[x[3] for x in _SUTTA_TRIPLETS])
    def test_iast_to_sinhala(self, iast, thai, sinhala):
        assert iast_to_sinhala(iast, aspiration=AspirationStyle.DIGRAPH) == sinhala

    @pytest.mark.parametrize("iast, thai, sinhala", [
        (i, t, s) for i, t, s, _ in _SUTTA_TRIPLETS
    ], ids=[x[3] for x in _SUTTA_TRIPLETS])
    def test_sinhala_to_iast(self, iast, thai, sinhala):
        assert sinhala_to_iast(sinhala, aspiration=AspirationStyle.DIGRAPH) == iast

    @pytest.mark.parametrize("iast, thai, sinhala", [
        (i, t, s) for i, t, s, _ in _SUTTA_TRIPLETS
    ], ids=[x[3] for x in _SUTTA_TRIPLETS])
    def test_thai_to_sinhala_via_iast(self, iast, thai, sinhala):
        """Full cross-script: Thai → IAST → Sinhala."""
        intermediate = to_iast(thai, aspiration=AspirationStyle.DIGRAPH)
        assert iast_to_sinhala(intermediate, aspiration=AspirationStyle.DIGRAPH) == sinhala
