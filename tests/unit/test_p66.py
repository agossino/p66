import pathlib
from typing import Dict, Any

import pytest

from p66 import p66
import exam2pdf


def test_contentmix_no_ini_file():
    """GIVEN ContentMix call without argument
    THEN no exception is raised
    """
    p66.ContentMix()
    assert True


def test_contentmix_parameter(conf_contents_general, setup_in_current):
    """GIVEN an ini file to ContentMix
    THEN parameter are set
    """
    file_path = pathlib.Path("conf.ini")

    cont = p66.ContentMix(file_path)

    assert cont.parameters == conf_contents_general


def test_parameter_delivery_default(tmp_path, setup_dirs, simple_exam, monkeypatch):
    """GIVEN no parameters in configuration ini file
    WHEN a destination in given in to_pdf call
    THEN given destination
    AND default parameters are found
    """

    class MonkeyWin(p66.ContentMix):
        def infobox(self, title, text, *args):
            pass

    monkeypatch.setattr(p66, "ContentMix", MonkeyWin)
    cont = p66.ContentMix(pathlib.Path("conf.ini"))

    copy_of_pdf_default_param = cont._pdf_default_param.copy()
    copy_of_pdf_default_param["destination"] = tmp_path

    cont.to_pdf(simple_exam, tmp_path)

    assert copy_of_pdf_default_param == cont._pdf_default_param


def test_parameter_delivery_set1(
    tmp_path, conf_contents_pdf, setup_in_home, simple_exam, monkeypatch
):
    """GIVEN one parameter in configuration ini file
    WHEN a destination in given in to_pdf call
    THEN given destination
    AND parameter in configuration ini file
    AND default parameters are found
    """

    class MonkeyWin(p66.ContentMix):
        def infobox(self, title, text, *args):
            pass

    class Monkey:
        argument = None
        arguments = {}

        @staticmethod
        def print(self, **kwargs):
            new_kwargs = {}
            for key in kwargs:
                new_kwargs[key.replace("_", " ")] = kwargs[key]
            Monkey.arguments = new_kwargs
            pass

    monkeypatch.setattr(p66, "ContentMix", MonkeyWin)
    monkeypatch.setattr(exam2pdf.Exam, "print", Monkey.print)
    cont = p66.ContentMix()

    copy_of_pdf_default_param = cont._pdf_default_param.copy()
    copy_of_pdf_default_param.update(conf_contents_pdf["pdf"])
    copy_of_pdf_default_param["destination"] = tmp_path

    cont.to_pdf(simple_exam, tmp_path)

    assert Monkey.arguments == copy_of_pdf_default_param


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
