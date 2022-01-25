import logging
import gettext
from tkinter import Menu, Label, YES, BOTH
from pathlib import Path
from typing import Dict, Any

import exam2pdf

from p66.parameter import Parameter, ParameterException
from p66.utility import set_i18n
from p66.guimixin import MainWindow
from p66 import __version__

Parameters = Dict[str, Any]

_ = set_i18n().gettext

EXAM_PDF_FILE = "Exam.pdf"
CHECKER_PDF_FILE = "Checker.pdf"

APP_NAME = "p66"
LOGGER = logging.getLogger(APP_NAME)
LOGGER.setLevel(logging.DEBUG)
fh = logging.FileHandler(APP_NAME + ".log")
formatter = logging.Formatter(
    "%(asctime)s %(name)s %(levelname)s %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
)
fh.setFormatter(formatter)
LOGGER.addHandler(fh)
LOGGER.info(f"{APP_NAME} version {__version__} started")


def main():
    """Reads parameter and start loop."""
    this_script_path = Path(__file__)
    locale = this_script_path.parent / "locale"
    gettext.bindtextdomain("exam2pdf", localedir=locale)
    c = ContentMix()
    c.mainloop()


def load_parameters(app_conf_file: Path) -> Dict[str, Any]:
    integer_options = ("n_copies",)
    boolean_options = ("questions_shuffle", "answers_shuffle")

    param: Parameter = Parameter(
        integers=integer_options, booleans=boolean_options
    )
    try:
        param.load_from_ini(app_conf_file)
    except ParameterException:
        return {}
    else:
        return param.dictionary


class ContentMix(MainWindow):
    """
    This class manages the interface of the application. It reads configuration file and let the
    user select questions file and destination folder.
    Options groups are:
    exam: load_sequence (Exam attribute);
    pdf_exam: show_up, answers_shuffle, questions_shuffle (Exam attribute); exam_file_name (Exam.print_exam
    arg); style, n_copies (Exam.print_exam kwarg); extra options delivered to ReportLab;
    pdf_checker: check_file_name (Exam.print_checker arg); style (Exam print_checker kwarg); extra options
    delivered to ReportLab;
    DictReader: any arguments is delivered to csv.DictReader
    """

    def __init__(self, app_conf_file: Path = Path("conf.ini")):
        """Get application parameters and show the main window."""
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

        if self.parameters == {}:
            self.infobox(_("Caution"), _("No parameter loaded!"))

    def read_input_file(self):
        input_file, destination = self.enter_openfile()
        if input_file.is_file() and destination.is_dir():
            self.to_pdf(input_file, destination)
            # threading.Thread(target=self.to_pdf, args=(input_file, destination))
            return

        source_dest_label = _("Invalid source file and destination folder")
        self.errorbox(source_dest_label)

    def to_pdf(self, input_file: Path, destination: Path):
        """
        Save the given questions file in pdf

        Exam is saved in a pdf file in the destination folder. Options are got from ini file,
        already read.

        Args:
            input_file: questions file in csv format; image path in the csv file
            are relative to this file location
            destination: destination folder for the pdf file

        Return:
            None
        """
        exam = exam2pdf.Exam()

        exam_parameters = self.parameters.get("exam", {})
        pdf_exam_parameters = self.parameters.get("pdf_exam", {})
        pdf_checker_parameter = self.parameters.get("pdf_checker", {})
        csv_parameters = self.parameters.get("DictReader", {})

        LOGGER.debug("Parameter read: %s", self.parameters)

        sequence = exam_parameters.get("load_sequence")
        exam.load_sequence = () if sequence is None else sequence.split(",")

        pdf_exam_additional_params = pdf_exam_parameters.copy()

        show_up = pdf_exam_additional_params.pop("show_up", None)
        if show_up is not None:
            exam.show_up = show_up.split()
        exam.print_shuffled_answers = pdf_exam_additional_params.pop(
            "answers_shuffle", True
        )

        exam.print_shuffled_questions = pdf_exam_additional_params.pop(
            "questions_shuffle", False
        )

        try:
            exam.from_csv(input_file, **csv_parameters)
        except exam2pdf.Exam2pdfException as err:
            LOGGER.critical("Exam reading from csv failed: %s", err)
            self.errorbox(err)
            raise

        # exam_file_name = destination / pdf_exam_parameters.pop(
        #     "exam_file_name", EXAM_PDF_FILE
        # )
        exam_file_name = destination / pdf_exam_additional_params.pop(
            "exam_file_name", EXAM_PDF_FILE
        )

        # checker_file_name = destination / pdf_exam_parameters.pop(
        #     "checker_file_name", CHECKER_PDF_FILE
        # )

        try:
            exam.print_exam(exam_file_name, **pdf_exam_additional_params)
        except exam2pdf.Exam2pdfException as err:
            LOGGER.critical("Exam printing failed: %s", err)
            self.errorbox(err)
            raise

        pdf_checker_additional_params = pdf_checker_parameter.copy()
        checker_file_name = destination / pdf_checker_additional_params.pop(
            "checker_file_name", CHECKER_PDF_FILE
        )

        try:
            exam.print_checker(
                checker_file_name, **pdf_checker_additional_params
            )
        except exam2pdf.Exam2pdfException as err:
            LOGGER.critical("Checker printing failed: %s", err)
            self.errorbox(err)
            raise

        conv_done_label = _("Conversion done")
        title = _("Information")
        self.infobox(title, conv_done_label)

    def reload_params(self) -> None:
        app_config_file = self.get_app_config_file()
        self.parameters = load_parameters(app_config_file)
        if self.parameters != {}:
            message = _("Configuration file read")
            label = f"{message}: {app_config_file}"
            title = _("Information")
            self.infobox(title, label)
        else:
            self.infobox(_("Caution"), _("No parameter loaded!"))

    def show_version(self) -> None:
        """Show application version"""
        version_label = _("Version")
        self.infobox(
            version_label,
            "{app_name}: {version}".format(
                app_name=Path(__file__).stem, version=__version__
            ),
        )

    def show_handbook(self) -> None:
        """Show handbook/how-to (long text)."""
        help_file_name: Path = Path("help.txt")
        script_path: Path = Path(__file__).resolve().parent
        help_files = (help_file_name, script_path / help_file_name)
        try:
            for file in help_files:
                if file.exists():
                    self.handbook(file)
        except Exception as err:
            LOGGER.critical("Handbook opening failed: %s", err)
            self.errorbox(err)
            raise


if __name__ == "__main__":
    main()
