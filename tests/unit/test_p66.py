import pathlib

import pytest

from p66 import p66
import exam2pdf


def test_contentmix_no_ini_file():
    """GIVEN ContentMix call without argument
    THEN no exception is raised
    """
    p66.ContentMix()
    assert True


def test_contentmix_parameter(conf_contents, setup_in_current):
    """GIVEN ContentMix call with conf.ini
    THEN parameters are set
    """
    file_path = pathlib.Path("conf.ini")

    cont = p66.ContentMix(file_path)

    assert cont.parameters == conf_contents


def test_parameter_delivery_exam(
    tmp_path, conf_contents, setup_in_home, simple_exam_csv_file, monkeypatch
):
    """GIVEN a configuration ini file
    WHEN to_pdf is called
    THEN Exam.print_exam is called with destination exam file as argument
    AND pdf section as keyword argument
    """

    class MonkeyWin(p66.ContentMix):  # monkey info window
        def infobox(self, title, text, *args):
            pass

    class Monkey:
        args = tuple()
        kwargs = {}

        def print(self, *args, **kwargs):
            Monkey.args = args
            Monkey.kwargs = kwargs
            pass

        def print_checker(self, *args, **kwargs):
            pass

    monkeypatch.setattr(p66, "ContentMix", MonkeyWin)
    monkeypatch.setattr(exam2pdf.Exam, "print_exam", Monkey.print)
    monkeypatch.setattr(exam2pdf.Exam, "print_checker", Monkey.print_checker)

    cont = p66.ContentMix()
    cont.to_pdf(simple_exam_csv_file, tmp_path)

    assert Monkey.args[0] == tmp_path / p66.EXAM_PDF_FILE
    assert Monkey.kwargs == conf_contents["pdf_exam"]


def test_parameter_delivery_checker(
    tmp_path, conf_contents, setup_in_home, simple_exam_csv_file, monkeypatch
):
    """GIVEN a configuration ini file
    WHEN to_pdf is called
    THEN Exam.print_checker is called with destination exam file as argument
    AND pdf section as keyword argument
    """

    class MonkeyWin(p66.ContentMix):  # monkey info window
        def infobox(self, title, text, *args):
            pass

    class Monkey:
        args = tuple()
        kwargs = {}

        def print_checker(self, *args, **kwargs):
            Monkey.args = args
            Monkey.kwargs = kwargs
            pass

        def print_exam(self, *args, **kwargs):
            pass

    monkeypatch.setattr(p66, "ContentMix", MonkeyWin)
    monkeypatch.setattr(exam2pdf.Exam, "print_checker", Monkey.print_checker)
    monkeypatch.setattr(exam2pdf.Exam, "print_exam", Monkey.print_exam)

    cont = p66.ContentMix()
    cont.to_pdf(simple_exam_csv_file, tmp_path)

    assert Monkey.args[0] == tmp_path / p66.CHECKER_PDF_FILE
    assert Monkey.kwargs == conf_contents.get("pdf_checker", {})


def test_parameter_delivery_csv(
    tmp_path, conf_contents, setup_in_home, simple_exam_csv_file, monkeypatch
):
    """GIVEN a configuration ini file
    WHEN to_pdf is called
    THEN Exam.from_csv is called with csv source file as argument
    AND dictreader section as keyword argument
    """

    class MonkeyWin(p66.ContentMix):  # monkey info window
        def infobox(self, title, text, *args):
            pass

    class Monkey:
        args = tuple()
        kwargs = {}

        def from_csv(self, *args, **kwargs):
            Monkey.args = args
            Monkey.kwargs = kwargs
            pass

        def print(self, *args, **kwargs):
            pass

        def print_checker(self, *args, **kwargs):
            pass

    monkeypatch.setattr(p66, "ContentMix", MonkeyWin)
    monkeypatch.setattr(exam2pdf.Exam, "print_exam", Monkey.print)
    monkeypatch.setattr(exam2pdf.Exam, "print_checker", Monkey.print_checker)
    monkeypatch.setattr(exam2pdf.Exam, "from_csv", Monkey.from_csv)

    cont = p66.ContentMix()
    cont.to_pdf(simple_exam_csv_file, tmp_path)

    assert Monkey.args[0] == tmp_path / simple_exam_csv_file
    assert Monkey.kwargs == conf_contents["DictReader"]


def test_contentmix_no_cvs_file(tmp_path, monkeypatch):
    """GIVEN a cvs file
    WHEN the given file is not found
    THEN Exam2pdf exception is raised
    """

    class MonkeyWin(p66.ContentMix):
        def errorbox(self, _):
            pass

    monkeypatch.setattr(p66, "ContentMix", MonkeyWin)

    cont = p66.ContentMix()
    with pytest.raises(exam2pdf.Exam2pdfException):
        cont.to_pdf(tmp_path / "no_file", tmp_path)


def test_contentmix_cvs_image_not_found(
    tmp_path, setup_dirs, exam_with_wrong_picture, monkeypatch
):
    """GIVEN a cvs file
    WHEN an image path is not found
    THEN Exam2pdf exception is raised
    """

    class MonkeyWin(p66.ContentMix):
        def errorbox(self, _):
            pass

    monkeypatch.setattr(p66, "ContentMix", MonkeyWin)

    cont = p66.ContentMix()
    with pytest.raises(exam2pdf.Exam2pdfException):
        cont.to_pdf(exam_with_wrong_picture, tmp_path)
