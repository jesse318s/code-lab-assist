# Interactive Jupyter interface for generating code labs
import traceback
import ipywidgets as widgets
from IPython.display import HTML, clear_output, display
from code_lab_generator import CodeLabGenerator

class LabPanel:
    """Build and manage the code lab generation interface."""

    def __init__(self):
        self.code_lab_generator = CodeLabGenerator()

        self._setup_ui()
        self._apply_styles()
        display(self.container)

    def _setup_ui(self):
        self.lang_dropdown = widgets.Dropdown(
            options=list(self.code_lab_generator.templates.keys()),
            value="Python",
            description="Language:",
        )
        self.template_type = widgets.Dropdown(
            options=["function", "class"],
            value="function",
            description="Type:",
        )
        self.name_text = widgets.Text(
            value="",
            placeholder="problem_name",
            description="Name:",
        )
        self.problem_text = widgets.Textarea(
            value="",
            description="Description:",
        )
        self.params_text = widgets.Text(
            value="",
            placeholder="param1, param2",
            description="Parameters:",
        )
        self.generate_btn = widgets.Button(description="Generate")
        self.generate_btn.on_click(self._on_generate)
        self.status_display = widgets.HTML(value="")
        self.output = widgets.Output()
        self.container = widgets.VBox(
            [
                self.lang_dropdown,
                self.template_type,
                self.name_text,
                self.problem_text,
                self.params_text,
                self.generate_btn,
                self.status_display,
                self.output,
            ]
        )

        self.lang_dropdown.observe(self._update_template_types, names="value")

    def _apply_styles(self):
        layout_style = widgets.Layout(
            width="auto",
            margin="10px",
            border="1px solid #fff",
        )
        container_layout = widgets.Layout(
            width="100%",
            padding="10px",
        )
        style = """
            <style>
            .widget-label {
                color: #fff !important;
                background-color: #2D2D2D !important;
            }
            .jupyter-widgets {
                background-color: #2D2D2D !important;
                color: #fff !important;
            }
            .jp-OutputArea-output pre {
                color: #fff !important;
            }
            .error-message {
                color: #ff7675 !important;
                font-weight: bold;
                padding: 5px;
                margin-top: 10px;
            }
            .success-message {
                color: #00b894 !important;
                font-weight: bold;
                padding: 5px;
                margin-top: 10px;
            }
            </style>
        """

        for widget in [
            self.lang_dropdown,
            self.template_type,
            self.name_text,
            self.params_text,
            self.generate_btn,
        ]:
            widget.layout = layout_style

        self.problem_text.layout = widgets.Layout(
            width="90%",
            height="100px",
            margin="10px",
            border="1px solid #fff",
        )
        self.container.layout = container_layout

        display(HTML(style))

    def _update_template_types(self, change):
        language = change["new"]
        available_templates = self.code_lab_generator.templates.get(language, {})
        template_options = list(available_templates.keys())
        self.template_type.options = template_options

        if not template_options:
            return

        if self.template_type.value not in template_options:
            self.template_type.value = template_options[0]

    def _validate_inputs(self):
        errors = []

        if not self.name_text.value.strip():
            errors.append("Name field cannot be empty")
        elif " " in self.name_text.value:
            errors.append("Name should not contain spaces")

        if not self.problem_text.value.strip():
            errors.append("Description field cannot be empty")

        return errors

    def _show_status(self, message, status_type="info"):
        if status_type == "error":
            self.status_display.value = f'<div class="error-message">{message}</div>'

        if status_type == "success":
            self.status_display.value = f'<div class="success-message">{message}</div>'

    def _on_generate(self, _):
        with self.output:
            clear_output()

        validation_errors = self._validate_inputs()

        if validation_errors:
            error_msg = "<br>".join([f"- {error}" for error in validation_errors])
            self._show_status(
                f"Please fix the following errors:<br>{error_msg}", "error"
            )
            return

        with self.output:
            try:
                language = self.lang_dropdown.value
                name = self.name_text.value.strip()
                params = self.params_text.value.strip()
                desc = self.problem_text.value.strip()
                template_type = self.template_type.value

                if not isinstance(language, str) or not language:
                    self._show_status("No language", "error")
                    return

                if not isinstance(template_type, str) or not template_type:
                    self._show_status("No template type", "error")
                    return

                code = self.code_lab_generator.generate_code(
                    language,
                    name,
                    params,
                    desc,
                    template_type,
                )

                self._show_status(
                    f"Successfully generated {language} {template_type}", "success"
                )
                print(f"Generated {language} {template_type}:")
                print(f"\n```{language.lower()}")
                print(code)
                print("```")
            except Exception as error:
                error_details = traceback.format_exc()

                self._show_status(f"Unexpected error: {error}", "error")
                print(f"\nError: {error}")
                print("\nDetailed error information:")
                print(error_details)
