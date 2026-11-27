from odoo import api, fields, models
from odoo.tools import html2plaintext


class SaleOrderLine(models.Model):
    _inherit = "sale.order.line"

    note_html = fields.Html(
        string="Formatted note",
        sanitize=True,
        copy=True,
        help="Richly formatted text used on this note line and its invoice line.",
    )

    @api.model_create_multi
    def create(self, vals_list):
        lines = super().create(vals_list)
        for line in lines.filtered("note_html").filtered(
            lambda item: item.display_type == "line_note"
        ):
            plain_text = line._get_html_note_plain_name()
            if line.name != plain_text:
                super(SaleOrderLine, line).write({"name": plain_text})
        return lines

    def write(self, vals):
        result = super().write(vals)
        if "note_html" in vals:
            for line in self.filtered(lambda item: item.display_type == "line_note"):
                plain_text = line._get_html_note_plain_name()
                if line.name != plain_text:
                    super(SaleOrderLine, line).write({"name": plain_text})
        return result

    def _get_html_note_plain_name(self):
        self.ensure_one()
        return html2plaintext(self.note_html or "").strip()

    def _prepare_invoice_line(self, **optional_values):
        values = super()._prepare_invoice_line(**optional_values)
        if self.display_type == "line_note" and self.note_html:
            values["note_html"] = self.note_html
        return values
