import logging
import gettext
from tkinter import Menu, Label, YES, BOTH
from pathlib import Path
from typing import Dict, Any

import exam2pdf

from p66.parameter import Parameter
from p66.utility import set_i18n
from p66.guimixin import MainWindow
from p66 import __version__

Parameters = Dict[str, Any]

_ = set_i18n().gettext

EXAM_PDF_FILE = "Exam.pdf"
CHECKER_PDF_FILE = "Checker.pdf"


def main():
    """Reads parameter and start loop.
    """
    this_script_path = Path(__file__)
    locale = this_script_path.parent / "locale"
    gettext.bindtextdomain("exam2pdf", localedir=locale)
    c = ContentMix()
    c.mainloop()


def load_parameters(app_conf_file: Path) -> Parameters:
    integer_options = ("n_copies",)
    boolean_options = ("questions_shuffle", "answers_shuffle")

    param: Parameter = Parameter(
        integers=integer_options, booleans=boolean_options
    )
    param.load_from_ini(app_conf_file)

    return param.dictionary


class ContentMix(MainWindow):
    def __init__(self, app_conf_file: Path = Path("conf.ini")):
        """Get application parameters and show the main window.
        """
        self.app_conf_file: Path = app_conf_file
        self._DictReader_default_param: Parameters = {}
        self.parameters: Parameters = load_parameters(app_conf_file)
        MainWindow.__init__(self, Path(__file__).stem)
        self.geometry("500x500")
        welcome = _(
            """From table to PDF: print into a PDF file, a set of
multi choice questions, from a Comma Separated Value file."""
        )
        Label(self, text=welcome, wraplength=500).pack(expand=YES, fill=BOTH)

        menu = Menu(self)
        self.config(menu=menu)
        file = Menu(menu)

        convert_label = _("Convert")
        configure_label = _("Configure")
        exit_label = _("Exit")
        file_label = _("File")
        file.add_command(label=convert_label, command=self.read_input_file)
        file.add_command(label=configure_label, command=self.reload_params)
        file.add_command(label=exit_label, command=self.quit)
        menu.add_cascade(label=file_label, menu=file)

        info = Menu(menu)
        help_label = _("Help")
        handbook_label = _("Handbook")
        version_label = _("Version")
        info.add_command(label=handbook_label, command=self.show_handbook)
        info.add_command(label=version_label, command=self.show_version)
        menu.add_cascade(label=help_label, menu=info)

        self._info_label = _("Info")

    def read_input_file(self):
        input_file, destination = self.enter_openfile()
        if input_file.is_file() and destination.is_dir():
            import logging

            logging.warning("input file dest %s %s", input_file, destination)
            self.to_pdf(input_file, destination)
            # threading.Thread(target=self.to_pdf, args=(input_file, destination))
            return

        source_dest_label = _("Invalid source file and destination folder")
        self.errorbox(source_dest_label)

    def to_pdf(self, input_file: Path, destination: Path):
        exam = exam2pdf.Exam()

        pdf_exam_parameters = self.parameters.get("pdf_exam", {})
        pdf_checker_parameter = self.parameters.get("pdf_checker", {})
        exam_parameters = self.parameters.get("exam", {})
        dictreader_parameters = self.parameters.get("DictReader", {})

        sequence = exam_parameters.get("load_sequence")
        exam.load_sequence = () if sequence is None else sequence.split(",")

        show_up = pdf_exam_parameters.get("show_up")
        if show_up is not None:
            exam.show_up = show_up.split()
        exam.print_shuffled_answers = pdf_exam_parameters.pop(
            "answers_shuffle", True
        )
        exam.print_shuffled_questions = pdf_exam_parameters.pop(
            "questions_shuffle", False
        )

        try:
            exam.from_csv(input_file, **dictreader_parameters)
        except exam2pdf.Exam2pdfException as err:
            logging.critical("Exam reading from csv failed: %s", err)
            self.errorbox(err)
            raise

        exam_file_name = destination / pdf_exam_parameters.pop(
            "exam_file_name", EXAM_PDF_FILE
        )
        checker_file_name = destination / pdf_exam_parameters.pop(
            "checker_file_name", CHECKER_PDF_FILE
        )

        try:
            exam.print_exam(exam_file_name, **pdf_exam_parameters)
        except exam2pdf.Exam2pdfException as err:
            logging.critical("Exam printing failed: %s", err)
            self.errorbox(err)
            raise

        checker_style = pdf_checker_parameter.pop("style", "checker")

        try:
            exam.print_checker(
                checker_file_name, style=checker_style, **pdf_checker_parameter
            )
        except exam2pdf.Exam2pdfException as err:
            logging.critical("Checker printing failed: %s", err)
            self.errorbox(err)
            raise

        conv_done_label = _("Conversion done")
        self.infobox(self._info_label, conv_done_label)

    def reload_params(self) -> None:
        self.parameters = load_parameters(self.app_conf_file)
        message = _("Configuration file read")
        here = Path().cwd()
        label = f"{message}: {here / self.app_conf_file}"
        self.infobox(self._info_label, label)

    def show_version(self) -> None:
        """Show application version
        """
        version_label = _("Version")
        self.infobox(
            version_label,
            "{app_name}: {version}".format(
                app_name=Path(__file__).stem, version=__version__
            ),
        )

    def show_handbook(self) -> None:
        """Show handbook/how-to (long text).
        """
        help_file_name: str = "help.txt"
        script_path: Path = Path(__file__).resolve().parent
        try:
            self.handbook(str(script_path.joinpath(help_file_name)))
        except Exception as err:
            logging.critical("Handbook opening failed: %s", err)
            self.errorbox(err)
            raise


if __name__ == "__main__":
    main()
